"""Loads each model once at start-up."""
import config
from ml.speech_recognition import Transcriber


def load_sound_model(name=config.SOUND_MODEL):
    print("Sound model:", name)
    if name == "ced":
        try:
            from ml.ced_classifier import CedClassifier
            return CedClassifier()
        except Exception as e:
            print(f"Warning: CED unavailable ({e}); falling back to yamnet.")
    from ml.sound_classifier import SoundClassifier
    return SoundClassifier()


def load_models():
    print("Loading models...")
    return Transcriber(), load_sound_model()
