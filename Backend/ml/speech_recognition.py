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
    def __init__(self):
        self.utt_id = 0
        self.seq = 0
        self.reset()

    def reset(self):
        self.speech, self.pre = [], []
        self.silence = self.unsent = 0.0
        self.seq = 0

    def add(self, chunk):
        """Returns (audio, is_final, utt_id, seq) when Whisper should run, else None."""
        seconds = len(chunk) / config.RATE
        loud = chunk.std() > config.SPEECH_RMS
        if not self.speech:
            self.pre = (self.pre + [chunk])[-6:]   # keeps the first syllable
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

        if self.silence >= config.END_SILENCE or total >= config.MAX_UTTERANCE:
            self.seq += 1
            audio, utt_id, seq = np.concatenate(self.speech), self.utt_id, self.seq
            self.reset()
            return audio, True, utt_id, seq

        if self.unsent >= config.UPDATE_EVERY:
            self.unsent = 0.0
            self.seq += 1
            return np.concatenate(self.speech), False, self.utt_id, self.seq

        return None
