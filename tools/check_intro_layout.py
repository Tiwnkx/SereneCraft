"""Measure the intro layout with real font metrics: report overlaps and out-of-frame boxes."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageDraw, ImageFont

import make_v10_intro as m

probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
f_title = ImageFont.truetype(m.FONT_BD, 168)
f_sub = ImageFont.truetype(m.FONT_BD, 66)
f_small = ImageFont.truetype(m.FONT_BD, 34)
f_tag = ImageFont.truetype(m.FONT_BD, 30)
f_chip = ImageFont.truetype(m.FONT_BD, 30)
f_ctx = ImageFont.truetype(m.FONT_RG, 40)
f_mono = ImageFont.truetype(m.FONT_MONO, 22)

boxes: list[tuple[str, tuple[int, int, int, int]]] = []

TITLE_Y = 262
SUB_Y = 496
LINE_Y = 608
FEAT_Y = 656
CHIP_Y = 772
ITEMS = (("badminton_racket.png", 380, 1290, 560),
         ("basketball.png", 216, 1690, 748),
         ("stove_front.png", 200, 1046, 748))
TAGS = ["羽毛球 / 篮球", "石灶 / 砧板", "3 种作物", "2 个遗迹"]


def add(name: str, x: float, y: float, w: float, h: float) -> None:
    boxes.append((name, (int(x), int(y), int(x + w), int(y + h))))


def text_box(name: str, s: str, fnt, x: float, y: float) -> tuple[int, int, int, int]:
    l, t, r, b = probe.textbbox((x, y), s, font=fnt, anchor="la")
    boxes.append((name, (int(l), int(t), int(r), int(b))))
    return (int(l), int(t), int(r), int(b))


def text_w(s: str, fnt) -> float:
    return probe.textlength(s, font=fnt)


print("== title block ==")
title_w = sum(text_w(c, f_title) for c in "悠然工艺")
print("  width", round(title_w), "bbox", text_box("title", "悠然工艺", f_title, 128, TITLE_Y))
print("== subtitle ==")
print("  bbox", text_box("subtitle", "生活游乐场", f_sub, 132, SUB_Y))
print("== underline ==")
add("underline", 132, LINE_Y, 760, 16)
print("== feature line ==")
print("  bbox", text_box("feature", "羽毛球 · 篮球 · 厨房农耕 · 遗迹探索", f_small, 132, FEAT_Y))
print("== chips ==")
tx = 134.0
for tag in TAGS:
    w = text_w(tag, f_tag)
    add("chip " + tag, tx, CHIP_Y, w + 40, 58)
    tx += w + 54
print("  chips end x", round(tx))
print("== top chip ==")
chip = "MINECRAFT · FORGE 1.20.1"
cw = text_w(chip, f_chip)
add("top chip", 132, 150, cw + 52, 62)
print("== logo block ==")
add("logo", 1712, 48, 84, 84)
text_box("ctx SereneCraft", "SereneCraft", f_ctx, 1448, 56)
text_box("ver", "v1.0 FIRST RELEASE", f_mono, 1450, 108)
print("== footer ==")
add("footer line", 128, 986, 1664, 3)
text_box("footer text", "运动 · 厨房 · 农耕 · 遗迹 · 悠然生活", f_small, 128, 1004)
print("== items ==")
for name, size, x, y in ITEMS:
    add("item " + name, x, y, size, size)
    print(f"  {name}: ({x},{y}) -> ({x + size},{y + size})")

print()
print("== out of frame ==")
bad = False
for name, (l, t, r, b) in boxes:
    if l < 0 or t < 0 or r > m.W or b > m.H:
        print(f"  OUT {name} {l},{t},{r},{b}")
        bad = True
if not bad:
    print("  none")

print()
print("== overlaps ==")
found = False
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        n1, a = boxes[i]
        n2, b = boxes[j]
        ix = min(a[2], b[2]) - max(a[0], b[0])
        iy = min(a[3], b[3]) - max(a[1], b[1])
        if ix > 2 and iy > 2:
            print(f"  OVERLAP {n1} x {n2} area {ix * iy}px  ({ix}x{iy})")
            found = True
if not found:
    print("  none")
