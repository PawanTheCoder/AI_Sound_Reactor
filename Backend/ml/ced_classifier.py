"""CED-Tiny sound tagging through sherpa-onnx. Uses the same labels as YAMNet."""
import csv

import numpy as np
import sherpa_onnx

from ml.sound_classifier import MODELS, SoundClassifier

class CedClassifier(SoundClassifier):
    window = 32000  # 2 s at 16 kHz

    def __init__(self):
        folder = MODELS / "ced"
        with open(folder / "class_labels_indices.csv", newline="", encoding="utf-8") as f:
            self.names = [row["display_name"] for row in csv.DictReader(f)]
        model = sherpa_onnx.AudioTaggingModelConfig(
            ced=str(folder / "model.int8.onnx"), num_threads=1)
        self.tagger = sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(
            model=model, labels=str(folder / "class_labels_indices.csv"),
            top_k=len(self.names)))
        self._group_labels()

    def scores(self, audio):
        stream = self.tagger.create_stream()
        stream.accept_waveform(16000, audio)
        scores = [0.0] * len(self.names)
        for event in self.tagger.compute(stream):
            scores[event.index] = event.prob
        return np.array(scores, dtype=np.float32)

    def _frame_scores(self, audio):
        return self.scores(audio).reshape(1, -1)
