"""Environmental sound classification with YAMNet (ONNX).

Category definitions, thresholds, weights, and urgent/priority rules live in
ml/sound_categories.py so they stay decoupled from inference logic.
"""
import csv
from pathlib import Path

import numpy as np
import onnxruntime as ort

from ml.sound_categories import (
    CATEGORIES,
    CHILDREN,
    LABELS,
    PRIORITY,
    SUPPRESSION_CLASSES,
    URGENT,
)

# 0.975 s at 16 kHz -> 1 crisp YAMNet frame (~2 ms on CPU) with zero lag from old audio.
WINDOW = 15600
MODELS = Path(__file__).resolve().parent.parent / "models"

# Windows quieter than this RMS (float32 in [-1, 1]) are treated as silence so mic hiss
# cannot trigger phantom detections while soft/distant speech still passes through.
MIN_SOUND_RMS = 0.001

# Only suppress weak non-urgent labels when Silence / Static / White noise strongly dominates.
SUPPRESSION_THRESHOLD = 0.80

# Once a label is active, allow it to stay active down to threshold * HYSTERESIS_RATIO
# to avoid flickering on borderline scores.
HYSTERESIS_RATIO = 0.85


class SoundClassifier:
    window = WINDOW

    def __init__(self):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1  # leave the other cores for Whisper
        self.session = ort.InferenceSession(
            str(MODELS / "yamnet.onnx"), options, providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name

        with open(MODELS / "yamnet_class_map.csv", newline="", encoding="utf-8") as f:
            self.names = [row["display_name"] for row in csv.DictReader(f)]
        self._group_labels()

    def _group_labels(self):
        name_to_idx = {name: i for i, name in enumerate(self.names)}
        self.groups = {}
        for label, cfg in CATEGORIES.items():
            missing = [n for n in cfg.classes if n not in name_to_idx]
            if missing:
                print(f"Warning: unknown class names for {label}: {missing}")
            self.groups[label] = [
                (name_to_idx[n], cfg.weight_for(n))
                for n in cfg.classes
                if n in name_to_idx
            ]
        self.suppress_indices = [
            name_to_idx[n] for n in SUPPRESSION_CLASSES if n in name_to_idx
        ]
        self.reset()

    def reset(self):
        self.streak = dict.fromkeys(CATEGORIES, 0)
        self.ema = dict.fromkeys(CATEGORIES, 0.0)
        self.active = set()

    def _frame_scores(self, audio):
        """Returns 2D float array of shape (num_frames, num_classes)."""
        out = self.session.run(None, {self.input_name: audio.astype(np.float32)})[0]
        return out.reshape(-1, len(self.names))

    def scores(self, audio):
        """Backward-compatible 1D max score across frames."""
        return self._frame_scores(audio).max(axis=0)

    def _aggregate_category(self, frame_scores, cfg, group):
        if not group:
            return 0.0
        idxs = [i for i, _ in group]
        weights = np.array([w for _, w in group], dtype=np.float32)
        weighted = frame_scores[:, idxs] * weights
        per_frame_best = weighted.max(axis=1)
        if cfg.agg == "max" or len(per_frame_best) == 1:
            return float(per_frame_best.max())
        # Blend mean and max for sustained sounds so one noisy frame doesn't dominate
        # without erasing sounds that have brief natural pauses (like speech).
        return float(0.35 * per_frame_best.mean() + 0.65 * per_frame_best.max())

    def classify(self, audio, threshold_offset=0.0):
        """audio: float32 in [-1, 1]. Returns (label or None, percent, top 3).

        threshold_offset: negative values make detection more sensitive, positive stricter.
        """
        audio = np.asarray(audio, dtype=np.float32)
        if audio.size == 0 or float(np.sqrt(np.mean(audio * audio))) < MIN_SOUND_RMS:
            # Decay gently on silence instead of running inference on pure hiss.
            for label, cfg in CATEGORIES.items():
                self.ema[label] *= 0.5
                self.streak[label] = 0
            self.active.clear()
            return None, 0, []

        if type(self).scores is SoundClassifier.scores or type(self)._frame_scores is not SoundClassifier._frame_scores:
            frame_scores = self._frame_scores(audio)
        else:
            # Support subclasses that only override scores(audio) -> 1D array.
            frame_scores = np.asarray(self.scores(audio), dtype=np.float32).reshape(1, -1)

        max_scores = frame_scores.max(axis=0)
        mean_scores = frame_scores.mean(axis=0)
        top = [
            (self.names[i], round(float(max_scores[i]), 2))
            for i in np.argsort(max_scores)[::-1][:3]
        ]

        quiet_dominated = (
            max((float(mean_scores[i]) for i in self.suppress_indices), default=0.0)
            >= SUPPRESSION_THRESHOLD
        )

        passed = {}
        new_active = set()
        for label, cfg in CATEGORIES.items():
            raw = self._aggregate_category(frame_scores, cfg, self.groups[label])

            effective_threshold = max(0.05, min(0.95, cfg.threshold + threshold_offset))
            prev_ema = self.ema[label]
            # Instant attack on rising scores so an earlier quiet window never hides a real
            # detection; smooth decay on falling scores to prevent flickering during pauses.
            if raw >= prev_ema:
                smooth = raw
            else:
                alpha = cfg.ema_alpha * 0.7
                smooth = alpha * raw + (1.0 - alpha) * prev_ema
            self.ema[label] = smooth

            if quiet_dominated and not cfg.urgent:
                self.streak[label] = 0
                continue

            cutoff = (
                effective_threshold * HYSTERESIS_RATIO
                if label in self.active
                else effective_threshold
            )
            if smooth >= cutoff:
                self.streak[label] += 1
            else:
                self.streak[label] = 0

            if self.streak[label] >= cfg.needed:
                passed[label] = smooth
                new_active.add(label)

        self.active = new_active
        if not passed:
            return None, 0, top
        priority_hits = [l for l in PRIORITY if l in passed]
        label = priority_hits[0] if priority_hits else max(passed, key=passed.get)
        specific = [c for c in CHILDREN.get(label, ()) if c in passed]
        if specific:
            label = max(specific, key=passed.get)
        return label, min(100, int(passed[label] * 100)), top
