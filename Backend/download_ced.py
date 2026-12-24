"""Run once: downloads CED-Tiny into models/ced/."""
import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

URL = ("https://github.com/k2-fsa/sherpa-onnx/releases/download/audio-tagging-models/"
       "sherpa-onnx-ced-tiny-audio-tagging-2024-04-19.tar.bz2")
SHA256 = "84baf315b57d61aa69480c4fee878dab54cbc7be3e877db334e65d8b087e23c3"

print("Downloading CED-Tiny...")
data = urllib.request.urlopen(URL, timeout=120).read()
if hashlib.sha256(data).hexdigest() != SHA256:
    raise SystemExit("Checksum mismatch; nothing saved.")

folder = Path(__file__).parent / "models" / "ced"
folder.mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as tar:
    for member in tar.getmembers():
        name = Path(member.name).name
        if name in ("model.int8.onnx", "class_labels_indices.csv"):
            (folder / name).write_bytes(tar.extractfile(member).read())
print("Done:", folder)
