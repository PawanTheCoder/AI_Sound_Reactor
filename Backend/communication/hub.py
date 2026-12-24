"""Shared live state and broadcast hub for ESP32, web dashboards, and mic clients."""
import asyncio
import json
import time
from collections import Counter, deque

import websockets

import config


class ReactorHub:
    def __init__(self, model_name: str = config.SOUND_MODEL):
        self.model_name = model_name
        self.started_at = time.time()
        self.mode = "sound"
        self.sensitivity_offset = 0.0  # -0.15 (more sensitive) .. +0.15 (stricter)
        self.esp_ws = None
        self.esp_last_seen = None
        self.mic_clients = set()
        self.web_clients = set()
        self.last_sound = None
        self.last_speech = None
        self.last_levels = {"peak": 0.0, "rms": 0.0, "clipped": 0.0}
        self.history = deque(maxlen=config.HISTORY_LIMIT)
        self.counts = Counter()

    def status_snapshot(self) -> dict:
        return {
            "type": "status",
            "mode": self.mode,
            "model": self.model_name,
            "esp_connected": self.esp_ws is not None,
            "esp_last_seen": self.esp_last_seen,
            "mic_active": bool(self.mic_clients),
            "web_clients": len(self.web_clients),
            "sensitivity_offset": round(self.sensitivity_offset, 2),
            "uptime_s": int(time.time() - self.started_at),
            "last_sound": self.last_sound,
            "last_speech": self.last_speech,
            "levels": self.last_levels,
            "counts": dict(self.counts.most_common(12)),
            "history": list(self.history),
        }

    def record_sound(self, label: str, conf: int, urgent: bool, top: list, source: str):
        event = {
            "type": "sound",
            "label": label,
            "conf": conf,
            "urgent": urgent,
            "top": top,
            "source": source,
            "ts": int(time.time() * 1000),
        }
        self.last_sound = event
        self.counts[label] += 1
        self.history.appendleft(event)
        return event

    def record_speech(self, text: str, source: str):
        event = {
            "type": "speech",
            "text": text,
            "final": True,
            "source": source,
            "ts": int(time.time() * 1000),
        }
        self.last_speech = event
        self.history.appendleft(event)
        return event

    async def broadcast(self, payload: dict):
        if not self.web_clients:
            return
        raw = json.dumps(payload)
        dead = []
        for ws in list(self.web_clients):
            try:
                await ws.send(raw)
            except (websockets.exceptions.ConnectionClosed, RuntimeError):
                dead.append(ws)
        for ws in dead:
            self.web_clients.discard(ws)

    async def set_mode(self, mode: str, notify_esp: bool = True):
        if mode not in ("sound", "speech"):
            return
        self.mode = mode
        if notify_esp and self.esp_ws is not None:
            try:
                await self.esp_ws.send(json.dumps({"type": "mode", "mode": mode}))
            except websockets.exceptions.ConnectionClosed:
                self.esp_ws = None
        await self.broadcast({
            "type": "mode",
            "mode": mode,
            "esp_connected": self.esp_ws is not None,
        })

    async def set_sensitivity(self, offset: float):
        self.sensitivity_offset = max(-0.15, min(0.15, float(offset)))
        await self.broadcast({
            "type": "sensitivity",
            "sensitivity_offset": round(self.sensitivity_offset, 2),
        })

    async def clear_history(self):
        self.history.clear()
        self.counts.clear()
        self.last_sound = None
        self.last_speech = None
        await self.broadcast({"type": "cleared"})

    async def trigger_test_alert(self, label: str = "ALARM"):
        event = {
            "type": "sound",
            "label": label,
            "conf": 100,
            "urgent": True,
            "top": [[label, 1.0]],
            "source": "test",
            "ts": int(time.time() * 1000),
        }
        await self.broadcast(event)
        if self.esp_ws is not None:
            try:
                await self.esp_ws.send(json.dumps({"type": "sound", "label": label, "conf": 100}))
            except websockets.exceptions.ConnectionClosed:
                self.esp_ws = None
