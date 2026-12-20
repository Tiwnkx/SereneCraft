import io
import tarfile
import urllib.request
from pathlib import Path

URL = "https://registry.npmmirror.com/@ffmpeg-installer/win32-x64/-/win32-x64-4.1.0.tgz"
OUT = Path(__file__).resolve().parents[1] / "tools" / "_ffmpeg"

OUT.mkdir(parents=True, exist_ok=True)
print("downloading...")
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=120).read()
print("got", len(raw), "bytes")

with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
    for member in tf.getmembers():
        print(" ", member.name, member.size)
    tf.extractall(OUT)

exe = OUT / "package" / "ffmpeg.exe"
print("ffmpeg at", exe, "exists =", exe.exists(), exe.stat().st_size if exe.exists() else 0)
