#!/usr/bin/env python3
"""像素风 SereneCraft 图标生成器（纯程序化绘制，无任何 AI 素材）。"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "promo"
OUT.mkdir(exist_ok=True)

GRID = 64
SCALE = 16  # 64 * 16 = 1024

# 调色板（有限色，像素风）
BG = (29, 61, 52)
BG_DK = (18, 40, 35)
CREAM = (236, 223, 176)
ORANGE = (224, 123, 42)
ORANGE_LT = (245, 169, 78)
ORANGE_DK = (170, 82, 22)
SEAM = (42, 26, 16)
GOLD = (232, 194, 90)
GOLD_LT = (248, 220, 130)
GOLD_DK = (176, 138, 52)
GREEN_DK = (46, 96, 46)
WHITE = (255, 236, 200)

px: list[list[tuple[int, int, int] | None]] = [[None] * GRID for _ in range(GRID)]


def put(x: int, y: int, c: tuple[int, int, int]) -> None:
    if 0 <= x < GRID and 0 <= y < GRID:
        px[y][x] = c


def in_round(x: int, y: int, x0: int, y0: int, x1: int, y1: int, r: int) -> bool:
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def draw_background() -> None:
    mask = [[in_round(x, y, 3, 3, 60, 60, 10) for x in range(GRID)] for y in range(GRID)]
    for y in range(GRID):
        for x in range(GRID):
            if mask[y][x]:
                edge = any(
                    not (0 <= x + dx < GRID and 0 <= y + dy < GRID and mask[y + dy][x + dx])
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                px[y][x] = CREAM if edge else BG
    rng = random.Random(7)
    for _ in range(40):
        x = rng.randint(6, 57)
        y = rng.randint(6, 57)
        if px[y][x] == BG:
            px[y][x] = BG_DK


def draw_shadow() -> None:
    for y in range(GRID):
        for x in range(GRID):
            if ((x - 32) / 15) ** 2 + ((y - 50) / 3.5) ** 2 <= 1:
                if px[y][x] == BG:
                    px[y][x] = BG_DK


def curve_pts(x0: float, y0: float, x1: float, y1: float, bend: float, n: int = 48) -> list[tuple[int, int]]:
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t + bend * math.sin(math.pi * t)
        y = y0 + (y1 - y0) * t
        pts.append((round(x), round(y)))
    out: list[tuple[int, int]] = []
    for p in pts:
        if not out or out[-1] != p:
            out.append(p)
    return out


def draw_stalk(x0: float, y0: float, x1: float, y1: float, bend: float) -> None:
    pts = curve_pts(x0, y0, x1, y1, bend)
    for (x, y) in pts:
        put(x, y, GREEN_DK)
    for i in range(len(pts) // 3, len(pts), 3):
        x, y = pts[i]
        put(x - 1, y, GOLD)
        put(x - 2, y, GOLD_DK)
        put(x + 1, y, GOLD)
        put(x + 2, y, GOLD_DK)
    x, y = pts[-1]
    put(x, y - 1, GOLD_LT)
    put(x, y - 2, GOLD)


def draw_ball(cx: int = 32, cy: int = 32, r: int = 16) -> None:
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 <= r * r:
                ld2 = (dx + 7) ** 2 + (dy + 7) ** 2
                if ld2 < 9:
                    c = WHITE
                elif ld2 < 49:
                    c = ORANGE_LT
                else:
                    c = ORANGE
                if dx + dy > 10:
                    c = ORANGE_DK
                put(x, y, c)
    for y in range(GRID):
        if (y - cy) ** 2 <= r * r:
            put(cx, y, SEAM)
    for x in range(GRID):
        if (x - cx) ** 2 <= r * r:
            put(x, cy, SEAM)
    for t in range(0, 181, 2):
        a = math.radians(t)
        x = round(cx - 8 * math.sin(a))
        y = round(cy - 15 * math.cos(a))
        put(x, y, SEAM)
        x = round(cx + 8 * math.sin(a))
        put(x, y, SEAM)


def build() -> None:
    draw_background()
    draw_shadow()
    draw_stalk(16, 60, 10, 42, -4)
    draw_stalk(48, 60, 54, 42, 4)
    draw_ball()


def to_image() -> Image.Image:
    im = Image.new("RGBA", (GRID, GRID), (0, 0, 0, 0))
    pix = im.load()
    for y in range(GRID):
        for x in range(GRID):
            c = px[y][x]
            if c is not None:
                pix[x, y] = c + (255,)
    return im.resize((GRID * SCALE, GRID * SCALE), Image.NEAREST)


def preview() -> None:
    chars = {
        BG: ".", BG_DK: ",", CREAM: "#", ORANGE: "O", ORANGE_LT: "o",
        ORANGE_DK: "d", SEAM: "X", GOLD: "G", GOLD_LT: "g", GOLD_DK: "b",
        GREEN_DK: "|", WHITE: "W",
    }
    for y in range(GRID):
        print("".join(chars.get(px[y][x], " ") for x in range(GRID)))


if __name__ == "__main__":
    build()
    preview()
    im = to_image()
    im.save(OUT / "serenecraft_pixel_icon_1024.png")
    im.resize((512, 512), Image.NEAREST).save(OUT / "serenecraft_pixel_icon_512.png")
    im.resize((128, 128), Image.NEAREST).save(OUT / "serenecraft_pixel_icon_128.png")
    print("saved", OUT / "serenecraft_pixel_icon_1024.png")
