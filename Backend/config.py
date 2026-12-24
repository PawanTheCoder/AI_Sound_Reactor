"""Settings, read from .env beside this file."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
env = ROOT / ".env"
if env.exists():
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8765"))
RATE = 16000                       # must match the ESP32 sketch
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base.en")
LANGUAGE = os.getenv("LANGUAGE", "en")
SPEECH_RMS = float(os.getenv("SPEECH_RMS", "0.028"))
UPDATE_EVERY = float(os.getenv("UPDATE_EVERY", "0.45"))
END_SILENCE = float(os.getenv("END_SILENCE", "0.40"))
MAX_UTTERANCE = float(os.getenv("MAX_UTTERANCE", "4.0"))
SOUND_EVERY = float(os.getenv("SOUND_EVERY", "0.20"))
DEBUG_SOUND = os.getenv("DEBUG_SOUND", "1") == "1"
RECORD_LABEL = os.getenv("RECORD_LABEL", "").upper()
DATASETS = ROOT.parent / "datasets"
SOUND_MODEL = os.getenv("SOUND_MODEL", "ced").lower()   # ced or yamnet
HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", "200"))
