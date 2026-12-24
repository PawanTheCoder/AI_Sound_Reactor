"""Level measurements for debugging. YAMNet and Whisper compute their own features."""
import numpy as np

def levels(audio):
    return {"peak": float(np.abs(audio).max()),
            "rms": float(audio.std()),
            "clipped": float(np.mean(np.abs(audio) > 0.99))}
