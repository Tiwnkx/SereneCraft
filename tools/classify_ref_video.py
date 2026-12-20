"""Classify each second of the reference video as static card or live footage.

A fixed title card barely changes between frames; gameplay footage changes a lot.
Mean absolute difference between consecutive 1 fps frames separates the two.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TMP = ROOT / "tools" / "_ref_probe"

frames = sorted(TMP.glob("p_*.png"))
arrs = [np.asarray(Image.open(p).convert("L"), dtype=np.float32) for p in frames]

print(f"{len(frames)} frames\n")
print(" sec   luma   motion   verdict")
print("-" * 46)

prev = None
segments: list[tuple[str, float, float]] = []
cur_kind = None
cur_start = 0.0

for i, a in enumerate(arrs):
    luma = float(a.mean())
    if prev is None:
        motion = 0.0
    else:
        motion = float(np.abs(a - prev).mean())
    prev = a

    if motion < 1.6:
        kind = "STATIC"
    elif motion < 6.0:
        kind = "slow"
    else:
        kind = "LIVE"
    bar = "#" * int(min(motion, 40))
    print(f"{i:>4}s {luma:>6.1f} {motion:>7.2f}   {kind:<7}{bar}")

    if kind != cur_kind:
        if cur_kind is not None:
            segments.append((cur_kind, cur_start, i))
        cur_kind = kind
        cur_start = i

segments.append((cur_kind, cur_start, len(arrs)))

print()
print("=== runs ===")
for kind, start, end in segments:
    print(f"  {kind:<7} {start:>3.0f}s - {end:>3.0f}s  ({end - start:.0f}s)")

static_total = sum(e - s for k, s, e in segments if k == "STATIC")
live_total = sum(e - s for k, s, e in segments if k == "LIVE")
slow_total = sum(e - s for k, s, e in segments if k == "slow")
total = len(frames)
print()
print(f"static {static_total}s ({static_total / total * 100:.0f}%), "
      f"live {live_total}s ({live_total / total * 100:.0f}%), "
      f"slow {slow_total}s ({slow_total / total * 100:.0f}%)")