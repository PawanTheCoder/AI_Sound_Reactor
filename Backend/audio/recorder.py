"""Saves incoming audio as 5 s WAV clips in datasets/<LABEL>/ for testing."""
import time
import wave

import config

CLIP_BYTES = 5 * config.RATE * 2

class Recorder:
    def __init__(self, label=config.RECORD_LABEL):
        self.label, self.buffer = label, bytearray()

    def add(self, data):
        if not self.label:
            return
        self.buffer += data
        if len(self.buffer) >= CLIP_BYTES:
            folder = config.DATASETS / self.label
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"{time.time_ns()}.wav"
            with wave.open(str(path), "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(config.RATE)
                f.writeframes(bytes(self.buffer))
            print("Saved", path)
            self.buffer.clear()
