"""Probe the reference promo video for text-band placement and shot rhythm.

No vision model is available, so this infers layout from image statistics:
 - edge density per row/column (text has dense high-contrast edges)
 - how often each band stays bright, i.e. an overlay that persists
 - per-second brightness, to spot fades and flat title cards
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = ROOT / "tools" / "_ffmpeg" / "package" / "ffmpeg.exe"
VIDEO = ROOT / "tools" / "_ref_video.mp4"
TMP = ROOT / "tools" / "_ref_probe"

TMP.mkdir(parents=True, exist_ok=True)

# 1 frame per second, downscaled for speed
print("extracting 1 fps probe frames...")
subprocess.run([
    str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
    "-i", str(VIDEO), "-vf", "fps=1,scale=640:-1", str(TMP / "p_%03d.png"),
], check=True)

frames = sorted(TMP.glob("p_*.png"))
print(f"{len(frames)} frames")

W, H = Image.open(frames[0]).size
print(f"probe size {W}x{H}")

edge_rows = np.zeros(H, dtype=np.float64)
edge_cols = np.zeros(W, dtype=np.float64)
luma = []

for path in frames:
    im = Image.open(path).convert("L")
    arr = np.asarray(im, dtype=np.float32)
    luma.append(float(arr.mean()))

    edges = np.asarray(im.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    # a text pixel is a strong edge: keep the top of the distribution
    mask = (edges > 60).astype(np.float32)
    edge_rows += mask.sum(axis=1)
    edge_cols += mask.sum(axis=0)

n = len(frames)
edge_rows /= n
edge_cols /= n

print()
print("=== rows with the densest edges (candidate caption bands) ===")
row_norm = edge_rows / max(1.0, edge_rows.max())
bands = []
in_band = False
for y in range(H):
    hot = row_norm[y] > 0.45
    if hot and not in_band:
        start = y
        in_band = True
    elif not hot and in_band:
        bands.append((start, y - 1, float(row_norm[start:y].max())))
        in_band = False
if in_band:
    bands.append((start, H - 1, float(row_norm[start:].max())))

for start, end, peak in bands:
    if end - start >= 4:
        print(f"  rows {start:>3}-{end:>3}  ({end - start + 1:>2}px, "
              f"{start / H * 100:>5.1f}%-{end / H * 100:>5.1f}% of height, peak {peak:.2f})")

print()
print("=== columns with the densest edges ===")
col_norm = edge_cols / max(1.0, edge_cols.max())
hot_cols = [x for x in range(W) if col_norm[x] > 0.7]
if hot_cols:
    print(f"  {len(hot_cols)} hot columns, range {min(hot_cols)}-{max(hot_cols)}")
    print(f"  as fraction: {min(hot_cols) / W * 100:.0f}% - {max(hot_cols) / W * 100:.0f}% of width")
else:
    print("  none above threshold")

print()
print("=== brightness per second ===")
for i, v in enumerate(luma):
    bar = "#" * int(v / 4)
    flag = ""
    if v < 25:
        flag = "  <- near black"
    elif v > 200:
        flag = "  <- near white"
    print(f"  {i:>3}s {v:>6.1f} {bar}{flag}")