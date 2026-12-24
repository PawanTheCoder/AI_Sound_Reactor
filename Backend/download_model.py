"""Run once: downloads YAMNet (ONNX) and its class list into models/."""
import hashlib
import urllib.request
from pathlib import Path

BASE = "https://huggingface.co/rostrumstudios/yamnet/resolve/main/"
FILES = {
    "yamnet.onnx": "1510041dce24a2e9e84ec546807ac408ae496da6d1ed41bc3ccba649623f8e19",
    "yamnet_class_map.csv": "cdf24d193e196d9e95912a2667051ae203e92a2ba09449218ccb40ef787c6df2",
}

folder = Path(__file__).parent / "models"
folder.mkdir(exist_ok=True)

for name, expected in FILES.items():
    print("Downloading", name)
    data = urllib.request.urlopen(BASE + name, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"Checksum mismatch for {name}; file not saved.")
    (folder / name).write_bytes(data)

print("Done")
