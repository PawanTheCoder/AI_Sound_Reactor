"""Whisper transcription and synchronized utterance chunking for live captions."""
import os
import re
import time

import numpy as np
from faster_whisper import WhisperModel

import config

# Exact single-token noise hallucinations Whisper produces on room hum/mumble.
_NOISE_RE = re.compile(
    r"^(?:\[.*?\]|\(.*?\)|\.*|m+h*m+|h+m+|uh+|um+|eh+|ah+|oh+|sh+)[.!?,\s]*$",
    re.IGNORECASE,
)


def clean_caption(text: str) -> str:
    """Normalizes whitespace and drops pure empty/noise hallucinations."""
    text = " ".join((text or "").split())
    if not text or _NOISE_RE.match(text):
        return ""
    return text


class Transcriber:
    def __init__(self):
        self.model = WhisperModel(
            config.WHISPER_MODEL,
            device="cpu",
            compute_type="int8",
            cpu_threads=min(8, os.cpu_count() or 4),
        )

    def transcribe(self, audio):
        start = time.perf_counter()
        audio = np.asarray(audio, dtype=np.float32)
        if audio.size == 0:
            return ""
        segments, _ = self.model.transcribe(
            audio - audio.mean(),
            language=config.LANGUAGE,
            beam_size=1,
            best_of=1,
            temperature=0.0,
            condition_on_previous_text=False,
            without_timestamps=True,
            word_timestamps=False,
            no_speech_threshold=0.6,
            log_prob_threshold=-1.0,
            vad_filter=True,
        )
        raw = " ".join(s.text.strip() for s in segments)
        text = clean_caption(raw)
        print(f"{len(audio)/config.RATE:.1f}s audio in {time.perf_counter()-start:.2f}s: {text or '(filtered)'}")
        return text


class Utterance:
    PRE_ROLL = 0.30      # audio kept from before speech starts (saves first syllables)
    SOFT_CUT = 0.70      # after this share of MAX_UTTERANCE, cut at any short pause
    SHORT_PAUSE = 0.15

    def __init__(self):
        self.utt_id = 0
        self.noise = config.SPEECH_RMS / 3   # running estimate of room noise
        self.reset()

    def reset(self):
        self.speech, self.pre = [], []
        self.silence = self.unsent = 0.0
        self.seq = 0

    def add(self, chunk):
        """Returns (audio, is_final, utt_id, seq) when Whisper should run, else None."""
        seconds = len(chunk) / config.RATE
        level = float(chunk.std())
        # Adapts to the room; SPEECH_RMS is now the ceiling, so soft voices still count.
        threshold = min(config.SPEECH_RMS, max(0.008, self.noise * 3.0))
        loud = level > threshold
        # Falls quickly, rises slowly, so speech does not inflate the noise floor.
        rate = 0.2 if level < self.noise else 0.002
        self.noise += rate * (level - self.noise)

        if not self.speech:
            self.pre.append(chunk)
            while sum(map(len, self.pre)) > self.PRE_ROLL * config.RATE:
                self.pre.pop(0)
            if loud:
                self.utt_id += 1
                self.seq = 0
                self.speech, self.pre = self.pre, []
                self.silence = self.unsent = 0.0
            return None

        self.speech.append(chunk)
        self.unsent += seconds
        self.silence = 0.0 if loud else self.silence + seconds
        total = sum(map(len, self.speech)) / config.RATE

        paused = self.silence >= config.END_SILENCE or (
            total >= config.MAX_UTTERANCE * self.SOFT_CUT
            and self.silence >= self.SHORT_PAUSE)
        if paused:
            return self._finish(len(self.speech))
        if total >= config.MAX_UTTERANCE:
            return self._finish(self._quietest_split(), keep_rest=True)

        if self.unsent >= config.UPDATE_EVERY:
            self.unsent = 0.0
            self.seq += 1
            return np.concatenate(self.speech), False, self.utt_id, self.seq
        return None

    def _quietest_split(self):
        """Chunk index of the quietest point in the last second (avoids cutting words)."""
        span = min(len(self.speech) - 1, int(config.RATE / max(1, len(self.speech[-1]))))
        start = len(self.speech) - span
        return start + int(np.argmin([c.std() for c in self.speech[start:]])) + 1

    def _finish(self, split, keep_rest=False):
        self.seq += 1
        result = np.concatenate(self.speech[:split]), True, self.utt_id, self.seq
        rest = self.speech[split:]
        self.reset()
        if keep_rest:          # carry the tail into the next sentence
            self.utt_id += 1
            self.speech = rest
        return result
