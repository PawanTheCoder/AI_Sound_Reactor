"""WebSocket routing for ESP32 (/), web dashboard (/web), and browser mic (/mic)."""
import asyncio
import json
import time
from urllib.parse import urlsplit

import numpy as np
import websockets

import config
from audio.feature_extraction import levels
from audio.preprocessing import pcm_to_float, remove_rumble
from audio.recorder import Recorder
from ml.sound_categories import URGENT
from ml.speech_recognition import Utterance


def _request_path(ws) -> str:
    req = getattr(ws, "request", None)
    if req is not None and getattr(req, "path", None):
        return urlsplit(req.path).path
    return "/"


async def handle_web_client(ws, hub):
    """Dashboard client: receives live updates and sends control commands."""
    hub.web_clients.add(ws)
    print(f"Web client connected ({len(hub.web_clients)} active)")
    try:
        await ws.send(json.dumps(hub.status_snapshot()))
        async for msg in ws:
            if not isinstance(msg, str):
                continue
            try:
                data = json.loads(msg)
            except json.JSONDecodeError:
                continue
            cmd = data.get("type")
            if cmd == "set_mode":
                await hub.set_mode(data.get("mode", ""), notify_esp=True)
            elif cmd == "set_sensitivity":
                await hub.set_sensitivity(data.get("offset", 0.0))
            elif cmd == "clear_history":
                await hub.clear_history()
            elif cmd == "test_alert":
                label = str(data.get("label", "ALARM")).upper()
                await hub.trigger_test_alert(label)
            elif cmd == "ping":
                await ws.send(json.dumps({"type": "pong", "ts": int(time.time() * 1000)}))
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        hub.web_clients.discard(ws)
        print(f"Web client disconnected ({len(hub.web_clients)} active)")


async def handle_audio_client(ws, transcriber, classifier, hub=None, source="esp32"):
    """Audio stream client (ESP32 on / or browser mic on /mic)."""
    is_esp = source == "esp32"
    print(f"{source.upper()} connected")
    if hub is not None:
        if is_esp:
            hub.esp_ws = ws
            hub.esp_last_seen = int(time.time() * 1000)
            await hub.broadcast({
                "type": "esp_status",
                "esp_connected": True,
                "esp_last_seen": hub.esp_last_seen,
            })
        else:
            hub.mic_clients.add(ws)
            await hub.broadcast({"type": "mic_status", "mic_active": True})

    classifier.reset()
    local_mode = hub.mode if hub is not None else "sound"
    utterance, recorder = Utterance(), Recorder()
    finals = asyncio.Queue()           # (audio, utt_id, seq) finished sentences
    partial = None                     # (audio, utt_id, seq) newest partial only
    latest_utt = 0
    latest_seq = 0
    last_sent = {}                     # (utt_id) -> (seq, text, final)
    wake = asyncio.Event()
    window = np.zeros(0, np.float32)
    fresh = 0
    sounds = asyncio.Queue(maxsize=1)

    def current_mode():
        return hub.mode if hub is not None else local_mode

    async def speech_worker():
        nonlocal partial
        while True:
            await wake.wait()
            wake.clear()
            while not finals.empty() or partial is not None:
                if not finals.empty():
                    audio, utt_id, seq = finals.get_nowait()
                    is_final = True
                    # If we fell behind, join waiting sentences into one Whisper call.
                    # One call costs about the same for 3 s or 12 s of audio.
                    while (not finals.empty()
                           and len(audio) + len(finals._queue[0][0]) <= 12 * config.RATE):
                        more, utt_id, seq = finals.get_nowait()
                        audio = np.concatenate((audio, more))
                else:
                    audio, utt_id, seq = partial
                    partial = None
                    is_final = False
                    # Drop stale partials before spending CPU on Whisper.
                    if utt_id < latest_utt or (utt_id == latest_utt and seq < latest_seq):
                        continue
                try:
                    text = await asyncio.to_thread(transcriber.transcribe, audio)
                    if not text or current_mode() != "speech":
                        continue
                    # Never let a slower earlier partial overwrite a newer sentence or final.
                    prev = last_sent.get(utt_id)
                    if not is_final and (utt_id < latest_utt or not finals.empty()):
                        continue
                    if prev is not None and (prev[2] and not is_final):
                        continue
                    if prev is not None and prev[0] >= seq and prev[2] == is_final:
                        continue
                    if prev is not None and prev[1] == text and prev[2] == is_final:
                        continue

                    last_sent[utt_id] = (seq, text, is_final)
                    # Keep only the most recent few utterance entries.
                    if len(last_sent) > 16:
                        for old_id in sorted(last_sent)[:-8]:
                            last_sent.pop(old_id, None)

                    payload = {
                        "type": "speech",
                        "text": text,
                        "final": is_final,
                        "utt": utt_id,
                        "seq": seq,
                    }
                    await ws.send(json.dumps(payload))
                    if hub is not None:
                        if is_final:
                            await hub.broadcast(hub.record_speech(text, source))
                        else:
                            await hub.broadcast({
                                **payload,
                                "source": source,
                                "ts": int(time.time() * 1000),
                            })
                except websockets.exceptions.ConnectionClosed:
                    return
                except Exception as e:
                    print("Transcription error:", e)

    async def sound_worker():
        while True:
            audio = remove_rumble(await sounds.get())
            try:
                offset = hub.sensitivity_offset if hub is not None else 0.0
                m = levels(audio)
                label, conf, top = await asyncio.to_thread(
                    classifier.classify, audio, offset
                )
                if config.DEBUG_SOUND:
                    print(f"[{source}] peak={m['peak']:.2f} rms={m['rms']:.3f} "
                          f"clipped={m['clipped']:.1%} {top} -> {label}")
                if hub is not None:
                    hub.last_levels = m
                    await hub.broadcast({
                        "type": "telemetry",
                        "levels": m,
                        "top": [[n, float(s)] for n, s in top],
                        "source": source,
                        "ts": int(time.time() * 1000),
                    })
                if label and (current_mode() == "sound" or label in URGENT):
                    urgent = label in URGENT
                    await ws.send(json.dumps({
                        "type": "sound",
                        "label": label,
                        "conf": conf,
                    }))
                    if hub is not None:
                        ev = hub.record_sound(
                            label,
                            conf,
                            urgent,
                            [[n, float(s)] for n, s in top],
                            source,
                        )
                        await hub.broadcast(ev)
            except websockets.exceptions.ConnectionClosed:
                return
            except Exception as e:
                print("Classification error:", e)

    tasks = [asyncio.create_task(speech_worker()), asyncio.create_task(sound_worker())]
    last_mode_seen = current_mode()
    try:
        async for msg in ws:
            # Handle mode changes triggered from the web dashboard.
            if current_mode() != last_mode_seen:
                last_mode_seen = current_mode()
                partial = None
                utterance.reset()
                classifier.reset()

            if isinstance(msg, str):
                if msg in ("sound", "speech"):
                    local_mode, partial = msg, None
                    last_mode_seen = msg
                    utterance.reset()
                    classifier.reset()
                    if hub is not None:
                        await hub.set_mode(msg, notify_esp=not is_esp)
                    print(f"[{source}] Mode:", msg)
                continue

            if is_esp:
                recorder.add(msg)
                if hub is not None:
                    hub.esp_last_seen = int(time.time() * 1000)

            chunk = pcm_to_float(msg)
            window = np.concatenate((window, chunk))[-classifier.window:]
            fresh += len(chunk)
            # Classify less often in speech mode so Whisper gets the CPU.
            every = config.SOUND_EVERY if current_mode() == "sound" else max(0.6, config.SOUND_EVERY)
            if len(window) == classifier.window and fresh >= every * config.RATE:
                fresh = 0
                if sounds.full():
                    sounds.get_nowait()
                sounds.put_nowait(window.copy())

            if current_mode() == "speech" and (result := utterance.add(chunk)):
                audio, is_final, utt_id, seq = result
                latest_utt = max(latest_utt, utt_id)
                if utt_id == latest_utt:
                    latest_seq = max(latest_seq, seq)
                if is_final:
                    finals.put_nowait((audio, utt_id, seq))
                    partial = None
                else:
                    partial = (audio, utt_id, seq)
                wake.set()
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        for task in tasks:
            task.cancel()
        if hub is not None:
            if is_esp and hub.esp_ws is ws:
                hub.esp_ws = None
                await hub.broadcast({
                    "type": "esp_status",
                    "esp_connected": False,
                    "esp_last_seen": hub.esp_last_seen,
                })
            elif not is_esp:
                hub.mic_clients.discard(ws)
                await hub.broadcast({
                    "type": "mic_status",
                    "mic_active": bool(hub.mic_clients),
                })
        print(f"{source.upper()} disconnected")


async def handle_client(ws, transcriber, classifier, hub=None):
    """Single WebSocket entrypoint dispatching by path."""
    path = _request_path(ws)
    if path == "/web" and hub is not None:
        await handle_web_client(ws, hub)
    elif path == "/mic":
        await handle_audio_client(ws, transcriber, classifier, hub=hub, source="browser_mic")
    else:
        await handle_audio_client(ws, transcriber, classifier, hub=hub, source="esp32")
