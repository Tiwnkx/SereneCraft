"""Render a 1.0 item showcase gallery image for Modrinth (1920x1080)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "serenecraft-1.0-build" / "src" / "main" / "resources" / "assets" / "serenecraft" / "textures"
OUT = ROOT / "promo" / "modrinth" / "gallery-items-1.0.png"

W, H = 1920, 1080
S = 2
CREAM = (234, 217, 166)
GREEN_DEEP = (10, 30, 28)
GREEN_MID = (24, 68, 59)

SECTIONS = [
    ("运动 SPORTS", [
        ("item/badminton_racket", "羽毛球拍"),
        ("item/shuttlecock", "羽毛球"),
        ("item/basketball", "篮球"),
        ("block/hoop_rim", "篮筐"),
        ("block/net", "球网"),
        ("item/sports_drink", "运动饮料"),
        ("item/champion_trophy", "冠军奖杯"),
    ]),
    ("厨房 KITCHEN", [
        ("block/stove_front", "石灶"),
        ("block/cutting_board_top", "砧板"),
        ("item/kitchen_knife", "菜刀"),
        ("item/fried_rice", "炒饭"),
        ("item/scallion_pancake", "葱油饼"),
        ("item/dumplings", "饺子"),
        ("item/hotpot", "小火锅"),
    ]),
    ("农耕 FARMING", [
        ("item/rice_seeds", "稻种"),
        ("item/chili_seeds", "辣椒种"),
        ("item/scallion_seeds", "小葱种"),
        ("item/rice", "水稻"),
        ("item/chili", "辣椒"),
        ("item/scallion", "小葱"),
        ("item/fries", "薯条"),
    ]),
    ("探索 EXPLORATION", [
        ("block/ancient_lantern", "远古灯"),
        ("item/ancient_coin", "远古钱币"),
        ("item/relic_fragment", "遗迹碎片"),
        ("block/rice_crop_stage7", "成熟水稻"),
        ("block/chili_crop_stage7", "成熟辣椒"),
        ("block/scallion_crop_stage7", "成熟小葱"),
        ("item/raw_fries", "生薯条"),
    ]),
]


def font(name: str, px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", px * S)


def main() -> None:
    img = Image.new("RGBA", (W * S, H * S), GREEN_DEEP + (255,))

    # vertical gradient
    top = Image.new("RGBA", (W * S, H * S), GREEN_MID + (255,))
    mask = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(mask)
    for y in range(H * S):
        md.line([(0, y), (W * S, y)], fill=int(255 * (1 - y / (H * S)) ** 0.75))
    img = Image.composite(top, img, mask)

    d = ImageDraw.Draw(img)

    # faint court arcs
    d.arc((120 * S, 620 * S, 1800 * S, 1900 * S), 180, 360, fill=CREAM + (26,), width=5 * S)
    d.arc((360 * S, 760 * S, 1560 * S, 1720 * S), 180, 360, fill=CREAM + (16,), width=3 * S)
    for x, y, r in ((240, 200, 3), (300, 260, 2), (1720, 240, 3), (1660, 320, 2), (960, 120, 2)):
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=CREAM + (80,))

    title_font = font("segoeuib.ttf", 64)
    sub_font = font("segoeui.ttf", 26)
    head_font = font("segoeuib.ttf", 30)
    name_font = font("segoeui.ttf", 21)

    d.text((110 * S, 120 * S), "SereneCraft 1.0.0", font=title_font, fill=CREAM + (255,), anchor="ls")
    d.text((112 * S, 168 * S), "Sports · Kitchen · Farming · Exploration", font=sub_font,
           fill=(216, 226, 207, 220), anchor="ls")
    d.line((110 * S, 210 * S, 1810 * S, 210 * S), fill=CREAM + (70,), width=2 * S)

    cell_w = 224
    cell_h = 200
    start_x = 120
    start_y = 300
    col_gap = 12

    for si, (head, entries) in enumerate(SECTIONS):
        y = start_y + si * 196
        d.text((start_x * S, y * S), head, font=head_font, fill=CREAM + (240,), anchor="ls")
        d.line((start_x * S, (y + 14) * S, (start_x + 260) * S, (y + 14) * S), fill=CREAM + (50,), width=2 * S)

        for i, (tex, label) in enumerate(entries):
            x = start_x + i * (cell_w + col_gap)
            cy = y + 118
            path = SRC / f"{tex}.png"
            if not path.exists():
                continue
            tile = Image.open(path).convert("RGBA")
            size = 96
            tile = tile.resize((size * S, size * S), Image.NEAREST)
            # slot
            d.rounded_rectangle(((x - 6) * S, (cy - 52) * S, (x + cell_w - 20) * S, (cy + 62) * S),
                                radius=14 * S, fill=(0, 0, 0, 40), outline=CREAM + (40,), width=2 * S)
            img.alpha_composite(tile, ((x + 8) * S, (cy - 48) * S))
            d.text(((x + cell_w / 2 - 14) * S, (cy + 78) * S), label, font=name_font,
                   fill=(224, 232, 214, 225), anchor="mm")

    d.text((110 * S, (H - 52) * S), "minecraft 1.20.1  ·  forge 47.x  ·  MIT", font=sub_font,
           fill=(200, 214, 195, 170), anchor="ls")
    d.text((1810 * S, (H - 52) * S), "github.com/Tiwnkx/SereneCraft", font=sub_font,
           fill=(200, 214, 195, 170), anchor="rs")

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(OUT, quality=92)
    print("gallery saved", OUT, out.size)


if __name__ == "__main__":
    main()
