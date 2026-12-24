import numpy as np


def pcm_to_float(data):
    """int16 bytes from the ESP32 -> float32 in [-1, 1]."""
    return np.frombuffer(data, np.int16).astype(np.float32) / 32768.0


def remove_dc(audio):
    """Centers the waveform around zero."""
    return audio - audio.mean()


def remove_rumble(audio, window_samples=641):
    """Fast DC + sub-bass rumble removal (~25 Hz at 16 kHz) without SciPy.

    Removes mic DC drift and breath/handling pops while preserving thunder and voices.
    """
    audio = audio.astype(np.float32, copy=False)
    if len(audio) < window_samples:
        return audio - audio.mean()
    half = window_samples // 2
    padded = np.pad(audio, (half, half), mode="edge")
    csum = np.empty(len(padded) + 1, dtype=np.float64)
    csum[0] = 0.0
    np.cumsum(padded, dtype=np.float64, out=csum[1:])
    baseline = ((csum[window_samples:] - csum[:-window_samples]) / window_samples).astype(np.float32)
    return audio - baseline
