"""Pixel-level sanity check on extracted intro frames (no vision model needed)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

FRAMES = Path(__file__).resolve().parents[1] / "promo" / "_frames"

REGIONS = {
    "title": (128, 299, 800, 464),
    "subtitle": (132, 511, 462, 575),
    "underline": (132, 608, 892, 624),
    "feature": (132, 664, 679, 698),
    "chips": (134, 772, 920, 830),
    "topchip": (132, 150, 604, 212),
    "racket": (1290, 560, 1670, 940),
    "ball": (1690, 748, 1906, 964),
    "stove": (1046, 748, 1246, 948),
    "logo": (1712, 48, 1796, 132),
    "footer": (128, 1004, 900, 1040),
}


def stats(im: np.ndarray, box: tuple[int, int, int, int]) -> dict[str, float]:
    l, t, r, b = box
    crop = im[t:b, l:r].astype(np.int16)
    lum = crop.mean(axis=2)
    mx = crop.max(axis=2).astype(np.int16)
    mn = crop.min(axis=2).astype(np.int16)
    sat = (mx - mn)
    return {
        "mean_lum": float(lum.mean()),
        "std_lum": float(lum.std()),
        "bright_frac": float((lum > 190).mean()),
        "saturated_frac": float((sat > 70).mean()),
        "colors": float(len(np.unique(crop.reshape(-1, 3) // 24, axis=0))),
    }


print(f"{'frame':<10}{'region':<12}{'mean':>7}{'std':>7}{'bright%':>9}{'sat%':>7}{'colors':>8}")
for f in sorted(FRAMES.glob("f_*.png")):
    arr = np.asarray(Image.open(f).convert("RGB"))
    for name, box in REGIONS.items():
        s = stats(arr, box)
        print(f"{f.stem:<10}{name:<12}{s['mean_lum']:>7.1f}{s['std_lum']:>7.1f}"
              f"{s['bright_frac'] * 100:>8.1f}%{s['saturated_frac'] * 100:>6.1f}%{s['colors']:>8.0f}")
    print()
