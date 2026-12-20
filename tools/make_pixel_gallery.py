#!/usr/bin/env python3
"""像素风 SereneCraft 画廊图生成器（纯程序化绘制，无任何 AI 素材）。

两张 1920x1080（320x180 画布 × 6 倍最近邻放大）：
  - gallery-cover.png      封面「生活游乐场」
  - gallery-items-1.0.png  物品与方块展示「Items & Blocks」
"""

from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "promo" / "modrinth"
TEX = ROOT.parent / "serenecraft-1.0-build" / "src" / "main" / "resources" / "assets" / "serenecraft" / "textures"

W, H = 320, 180
SCALE = 6  # 320*6 = 1920, 180*6 = 1080

FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_EN = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_EN_RG = r"C:\Windows\Fonts\segoeui.ttf"

CREAM = (236, 223, 176)
CREAM_DK = (200, 186, 140)
ORANGE = (232, 122, 46)
ORANGE_LT = (250, 170, 82)
GOLD = (232, 194, 90)
TEAL = (74, 200, 190)
DARK = (16, 34, 30)
DARK2 = (24, 48, 42)


def stamp_text(im: Image.Image, xy, text, font_path, px, color, anchor="la", shadow=None, thresh=105):
    """把文字渲染成硬边像素（阈值化去掉抗锯齿），再贴上画布。"""
    f = ImageFont.truetype(font_path, px)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=f, fill=255, anchor=anchor)
    mask = mask.point(lambda v: 255 if v >= thresh else 0)
    if shadow is not None:
        sm = mask.copy()
        smask = Image.new("L", im.size, 0)
        smask.paste(sm, (1, 1))
        im.paste(Image.new("RGBA", im.size, shadow + (255,)), (0, 0), smask)
    im.paste(Image.new("RGBA", im.size, color + (255,)), (0, 0), mask)


def paste_tex(im: Image.Image, name: str, x: int, y: int, size: int = 32) -> None:
    for sub in ("item", "block"):
        p = TEX / sub / name
        if p.exists():
            tile = Image.open(p).convert("RGBA").resize((size, size), Image.NEAREST)
            im.alpha_composite(tile, (x, y))
            return
    raise FileNotFoundError(name)


# ----------------------------------------------------------------------------
# 封面：生活游乐场
# ----------------------------------------------------------------------------

def make_cover() -> Image.Image:
    im = Image.new("RGBA", (W, H), DARK + (255,))
    d = ImageDraw.Draw(im)

    # 黄昏天空色带
    bands = [
        (0, 28, (22, 42, 60)),
        (28, 52, (38, 64, 90)),
        (52, 72, (76, 92, 112)),
        (72, 90, (150, 110, 100)),
        (90, 100, (210, 140, 95)),
        (100, 110, (240, 175, 110)),
    ]
    for y0, y1, c in bands:
        d.rectangle((0, y0, W, y1), fill=c)

    # 太阳
    d.ellipse((244, 32, 274, 62), fill=(255, 240, 190))
    d.ellipse((250, 38, 268, 56), fill=(255, 250, 220))

    # 像素云
    for cx, cy, w in ((120, 24, 28), (196, 38, 20), (58, 30, 22)):
        d.rectangle((cx, cy, cx + w, cy + 6), fill=(255, 242, 222))
        d.rectangle((cx + 6, cy - 4, cx + w - 6, cy + 2), fill=(255, 242, 222))

    # 远山
    d.polygon([(0, 104), (0, 84), (40, 70), (78, 86), (120, 68), (170, 90),
               (220, 72), (270, 88), (320, 74), (320, 104)], fill=(52, 86, 78))
    d.polygon([(0, 106), (0, 94), (60, 86), (110, 98), (160, 88), (220, 100),
               (280, 90), (320, 96), (320, 106)], fill=(60, 104, 72))

    # 草地与田垄
    for y in range(106, H):
        t = (y - 106) / (H - 106)
        c = (int(104 - 34 * t), int(136 - 40 * t), int(74 - 26 * t))
        d.line((0, y, W, y), fill=c)

    # 前景田垄（右下）
    for i in range(9):
        y = 148 + i * 5
        d.line((176, y, W, y - 2), fill=(156, 152, 82), width=1)
        for x in range(184 + (i % 2) * 6, W, 14):
            d.rectangle((x, y - 4, x + 2, y - 1), fill=(206, 190, 96))

    # 小屋（厨房）
    d.polygon([(26, 64), (66, 38), (106, 64)], fill=(86, 52, 40))
    d.rectangle((34, 64, 98, 114), fill=(216, 190, 145))
    d.rectangle((60, 86, 76, 114), fill=(122, 82, 48))
    d.rectangle((44, 72, 56, 86), fill=(255, 214, 130))
    d.rectangle((80, 72, 92, 86), fill=(255, 214, 130))
    d.line((50, 72, 50, 86), fill=(98, 68, 44))
    d.line((86, 72, 86, 86), fill=(98, 68, 44))
    d.rectangle((86, 32, 96, 50), fill=(110, 70, 50))
    for i, (sx, sy, s) in enumerate(((100, 26, 5), (106, 16, 6), (112, 8, 4))):
        d.rectangle((sx, sy, sx + s, sy + s), fill=(226, 214, 196))

    # 石灶（屋旁）
    d.rectangle((110, 92, 132, 114), fill=(140, 138, 128))
    d.rectangle((114, 98, 128, 106), fill=(60, 40, 30))
    d.rectangle((116, 100, 126, 104), fill=(240, 120, 50))

    # 篮球架
    d.rectangle((154, 72, 158, 116), fill=(150, 150, 150))
    d.rectangle((160, 62, 190, 90), fill=(240, 240, 235))
    d.rectangle((164, 66, 186, 82), fill=(200, 200, 195))
    d.rectangle((168, 88, 184, 91), fill=ORANGE)
    for i in range(4):
        d.line((170 + i * 4, 91, 170 + i * 4, 104), fill=(230, 230, 230))
    d.line((170, 100, 184, 100), fill=(230, 230, 230))

    # 球网（左侧球场）
    d.rectangle((112, 84, 114, 118), fill=(160, 160, 160))
    d.rectangle((144, 84, 146, 118), fill=(160, 160, 160))
    d.line((114, 86, 144, 86), fill=(240, 240, 240))
    for i in range(5):
        x = 118 + i * 5
        d.line((x, 86, x, 110), fill=(225, 225, 225))
    for j in range(4):
        y = 92 + j * 5
        d.line((114, y, 144, y), fill=(225, 225, 225))

    # 遗迹柱
    d.rectangle((250, 66, 258, 116), fill=(130, 130, 118))
    d.rectangle((282, 66, 290, 116), fill=(130, 130, 118))
    d.rectangle((242, 58, 298, 68), fill=(104, 104, 92))
    d.rectangle((246, 52, 294, 60), fill=(128, 126, 108))
    d.rectangle((266, 74, 276, 88), fill=(74, 238, 210))
    d.rectangle((268, 76, 274, 86), fill=(200, 255, 240))
    d.line((254, 68, 258, 96), fill=(64, 108, 66))
    d.line((288, 70, 284, 100), fill=(64, 108, 66))

    # 前景道具（贴图 2x）
    paste_tex(im, "basketball.png", 200, 128, 32)
    paste_tex(im, "badminton_racket.png", 118, 118, 32)

    # 标题区
    stamp_text(im, (12, 8), "SERENECRAFT", FONT_EN, 22, CREAM, shadow=(8, 16, 14))
    stamp_text(im, (12, 34), "悠然工艺", FONT_BD, 17, ORANGE_LT, shadow=(8, 16, 14))
    stamp_text(im, (12, 56), "生活游乐场", FONT_BD, 13, CREAM, shadow=(8, 16, 14))
    stamp_text(im, (12, 76), "SPORTS · KITCHEN · FARMING · EXPLORATION", FONT_EN_RG, 7,
               (226, 232, 214), shadow=(8, 16, 14))

    # 底部信息
    d.line((10, 164, W - 10, 164), fill=(236, 223, 176))
    stamp_text(im, (12, 167), "MINECRAFT 1.20.1 · FORGE 47.x · MIT", FONT_EN_RG, 7,
               (226, 232, 214), shadow=(8, 16, 14))
    stamp_text(im, (W - 12, 167), "github.com/Tiwnkx/SereneCraft", FONT_EN_RG, 7,
               (226, 232, 214), anchor="ra", shadow=(8, 16, 14))
    return im


# ----------------------------------------------------------------------------
# 物品展示：Items & Blocks
# ----------------------------------------------------------------------------

SECTIONS = [
    ("运动", "SPORTS", [
        ("item/badminton_racket.png", "羽毛球拍"),
        ("item/shuttlecock.png", "羽毛球"),
        ("item/basketball.png", "篮球"),
        ("block/hoop_rim.png", "篮筐"),
        ("block/net.png", "球网"),
        ("item/champion_trophy.png", "冠军奖杯"),
    ]),
    ("厨房", "KITCHEN", [
        ("block/stove_front.png", "石灶"),
        ("block/cutting_board_top.png", "砧板"),
        ("item/kitchen_knife.png", "菜刀"),
        ("item/fried_rice.png", "炒饭"),
        ("item/dumplings.png", "饺子"),
        ("item/hotpot.png", "小火锅"),
    ]),
    ("农耕", "FARMING", [
        ("item/rice_seeds.png", "稻种"),
        ("item/rice.png", "水稻"),
        ("item/chili.png", "辣椒"),
        ("item/scallion.png", "小葱"),
        ("item/scallion_pancake.png", "葱油饼"),
        ("item/fries.png", "薯条"),
    ]),
    ("探索", "EXPLORATION", [
        ("block/ancient_lantern.png", "远古灯"),
        ("item/ancient_coin.png", "远古钱币"),
        ("item/relic_fragment.png", "遗迹碎片"),
        ("block/hoop_backboard.png", "篮板"),
        ("block/net_pole.png", "球网立柱"),
        ("block/stove_top.png", "灶顶"),
    ]),
]


def paste_section_tex(im: Image.Image, rel: str, x: int, y: int, size: int = 32) -> None:
    tile = Image.open(TEX / rel).convert("RGBA").resize((size, size), Image.NEAREST)
    im.alpha_composite(tile, (x, y))


def make_items() -> Image.Image:
    im = Image.new("RGBA", (W, H), DARK + (255,))
    d = ImageDraw.Draw(im)

    # 底纹
    rng = random.Random(11)
    for _ in range(260):
        x, y = rng.randrange(W), rng.randrange(H)
        d.point((x, y), fill=DARK2)

    # 标题
    stamp_text(im, (8, 5), "SereneCraft 1.0.0", FONT_EN, 15, CREAM, shadow=(6, 12, 10))
    stamp_text(im, (8, 22), "ITEMS & BLOCKS", FONT_EN_RG, 7, ORANGE_LT, shadow=(6, 12, 10))
    d.line((8, 31, W - 8, 31), fill=CREAM_DK)

    col_w = 77
    x0 = 2
    for si, (cn, en, entries) in enumerate(SECTIONS):
        bx = x0 + si * (col_w + 2)
        stamp_text(im, (bx + 4, 34), cn, FONT_BD, 11, GOLD, shadow=(6, 12, 10))
        stamp_text(im, (bx + 4, 47), en, FONT_EN_RG, 6, (190, 206, 190), shadow=(6, 12, 10))
        for i, (rel, label) in enumerate(entries):
            col = i % 2
            row = i // 2
            tx = bx + 2 + col * 38
            ty = 60 + row * 38
            # 格子底
            d.rectangle((tx - 1, ty - 1, tx + 33, ty + 33), fill=(28, 58, 50), outline=(54, 96, 84))
            paste_section_tex(im, rel, tx, ty, 32)
            stamp_text(im, (tx + 16, ty + 35), label, FONT_BD, 7,
                       (226, 232, 214), anchor="ma", shadow=(6, 12, 10))

    # 底部
    d.line((8, 168, W - 8, 168), fill=CREAM_DK)
    stamp_text(im, (8, 171), "MINECRAFT 1.20.1 · FORGE 47.x · MIT", FONT_EN_RG, 7,
               (190, 206, 190), shadow=(6, 12, 10))
    stamp_text(im, (W - 8, 171), "github.com/Tiwnkx/SereneCraft", FONT_EN_RG, 7,
               (190, 206, 190), anchor="ra", shadow=(6, 12, 10))
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("gallery-cover.png", make_cover), ("gallery-items-1.0.png", make_items)):
        im = fn()
        big = im.convert("RGB").resize((W * SCALE, H * SCALE), Image.NEAREST)
        target = OUT / name
        big.save(target)
        print("saved", target, big.size)


if __name__ == "__main__":
    main()
