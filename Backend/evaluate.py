"""Tests the sound model on your recordings in datasets/<LABEL>/*.wav."""
import sys
import wave
from collections import Counter

import numpy as np

import config
from audio.preprocessing import pcm_to_float, remove_rumble
from ml.model_loader import load_sound_model
from ml.sound_categories import PRIORITY

def predict(classifier, audio):
    classifier.reset()
    audio = np.pad(audio, (0, max(0, classifier.window - len(audio))))
    step = int(config.SOUND_EVERY * config.RATE)
    found = Counter()
    for i in range(0, len(audio) - classifier.window + 1, step):
        label = classifier.classify(remove_rumble(audio[i:i + classifier.window]))[0]
        if label:
            found[label] += 1
    for urgent in PRIORITY:
        if found[urgent]:
            return urgent
    return found.most_common(1)[0][0] if found else "NONE"

def main():
    name = sys.argv[1].lower() if len(sys.argv) > 1 else config.SOUND_MODEL
    classifier, results = load_sound_model(name), []
    for path in sorted(config.DATASETS.glob("*/*.wav")):
        with wave.open(str(path)) as f:
            if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (config.RATE, 1, 2):
                print("Skipped (needs 16 kHz mono 16-bit):", path)
                continue
            audio = pcm_to_float(f.readframes(f.getnframes()))
        results.append((path.parent.name.upper(), predict(classifier, audio)))
    if not results:
        print("No recordings found.")
        return
    print(f"{'label':10}{'clips':>6}{'precision':>11}{'recall':>8}{'F1':>6}  predicted as")
    for label in sorted({t for t, _ in results}):
        preds = Counter(p for t, p in results if t == label)
        clips, hit = sum(preds.values()), preds[label]
        said = sum(p == label for _, p in results)
        precision, recall = hit / said if said else 0, hit / clips
        f1 = 2 * precision * recall / (precision + recall) if hit else 0
        print(f"{label:10}{clips:>6}{precision:>11.2f}{recall:>8.2f}{f1:>6.2f}  {dict(preds)}")
    print(f"Accuracy: {sum(t == p for t, p in results) / len(results):.0%}")

if __name__ == "__main__":
    main()
