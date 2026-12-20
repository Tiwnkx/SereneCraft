"""Create the Bilibili cover for SereneCraft 1.1 (1920x1080)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"D:\Documents\deepseek-harness\default-workspace\serenecraft")
OUT = ROOT / "promo"
OUT.mkdir(exist_ok=True)

W, H = 1920, 1080
FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

random.seed(11)


def font(path, size):
    return ImageFont.truetype(path, size)


f_chip = font(FONT_BD, 30)
f_small = font(FONT_BD, 34)
f_title = font(FONT_BD, 104)
f_main = font(FONT_BD, 170)
f_sub = font(FONT_BD, 48)
f_tag = font(FONT_BD, 30)
f_logo = font(FONT_MONO, 24)

im = Image.new("RGB", (W, H), (20, 30, 40))
d = ImageDraw.Draw(im)

# sky gradient
for y in range(660):
    t = y / 660
    r = int(24 + 116 * t)
    g = int(82 + 128 * t)
    b = int(126 + 94 * t)
    d.line((0, y, W, y), fill=(r, g, b))

# sun glow
sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sun)
for radius, alpha in [(260, 18), (190, 28), (130, 45), (86, 120)]:
    sd.ellipse((1480 - radius, 190 - radius, 1480 + radius, 190 + radius),
               fill=(255, 226, 140, alpha))
sun = sun.filter(ImageFilter.GaussianBlur(22))
im = Image.alpha_composite(im.convert("RGBA"), sun)
d = ImageDraw.Draw(im)
d.ellipse((1428, 138, 1532, 242), fill=(255, 238, 170))

# pixel clouds
for cx, cy, scale in [(250, 150, 1.3), (760, 105, 0.8), (1220, 300, 0.6)]:
    for rect in [(0, 22, 58, 40), (16, 8, 50, 48), (44, 16, 86, 44), (70, 24, 110, 40)]:
        x0, y0, x1, y1 = rect
        d.rectangle((cx + x0 * scale, cy + y0 * scale,
                     cx + x1 * scale, cy + y1 * scale),
                    fill=(250, 246, 232))

# distant sea
for y in range(600, 760):
    t = (y - 600) / 160
    d.line((0, y, W, y), fill=(int(34 + 20 * t), int(128 - 40 * t), int(150 - 35 * t)))
for i in range(26):
    y = 610 + i * 6
    x = 40 + (i * 137) % 1760
    d.line((x, y, x + 90, y), fill=(130, 214, 210))

# beach
for y in range(740, H):
    t = (y - 740) / (H - 740)
    d.line((0, y, W, y), fill=(int(226 - 28 * t), int(190 - 34 * t), int(132 - 38 * t)))

# wet sand line
for y in range(742, 790):
    d.line((0, y, W, y), fill=(198, 169, 124))

# net poles
pole_w = 16
for px in (890, 1748):
    d.rectangle((px, 538, px + pole_w, 892), fill=(64, 53, 42))
    d.rectangle((px + 4, 538, px + 8, 892), fill=(126, 104, 76))

# net body
x0, x1, y0, y1 = 906, 1748, 570, 760
for yy in range(y0 + 24, y1, 13):
    d.line((x0, yy, x1, yy), fill=(225, 229, 218))
for xx in range(x0, x1, 13):
    d.line((xx, y0 + 24, xx, y1), fill=(225, 229, 218))
d.rectangle((x0, y0, x1, y0 + 24), fill=(246, 247, 238))
d.rectangle((x0, y0 + 96, x1, y0 + 112), fill=(52, 143, 168))
d.line((x0, y1, x1, y1), fill=(240, 240, 228), width=4)
# net shadow
net_shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ns = ImageDraw.Draw(net_shadow)
ns.rectangle((x0 + 40, y1 + 10, x1 + 40, y1 + 46), fill=(70, 45, 25, 55))
net_shadow = net_shadow.filter(ImageFilter.GaussianBlur(14))
im = Image.alpha_composite(im, net_shadow)
d = ImageDraw.Draw(im)

# boss silhouette, right edge behind net
boss = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(boss)
bx, by = 1790, 420
# shoulders / body
bd.polygon([(bx - 110, by + 150), (bx + 110, by + 150), (bx + 145, by + 360),
            (bx - 145, by + 360)], fill=(28, 25, 22, 255))
bd.rectangle((bx - 128, by + 150, bx + 128, by + 228), fill=(43, 38, 30, 255))
bd.rectangle((bx - 125, by + 330, bx + 125, by + 364), fill=(176, 126, 35, 255))
# head
bd.ellipse((bx - 92, by - 20, bx + 92, by + 160), fill=(58, 66, 42, 255))
bd.rectangle((bx - 92, by + 80, bx + 92, by + 160), fill=(44, 52, 34, 255))
# crown
for cx0, height in [(-74, 92), (-30, 124), (14, 110), (58, 78)]:
    bd.polygon([(bx + cx0, by - 10), (bx + cx0 + 26, by - 10 - height),
                (bx + cx0 + 52, by - 10)], fill=(213, 162, 52, 255))
bd.rectangle((bx - 84, by - 16, bx + 84, by + 8), fill=(213, 162, 52, 255))
# brow and eyes
bd.rectangle((bx - 70, by + 34, bx + 70, by + 56), fill=(18, 18, 14, 255))
for ex in (bx - 58, bx + 26):
    bd.rectangle((ex, by + 58, ex + 34, by + 76), fill=(92, 255, 235, 255))
    bd.rectangle((ex + 10, by + 62, ex + 22, by + 70), fill=(220, 255, 248, 255))
# mouth / teeth
bd.rectangle((bx - 50, by + 108, bx + 50, by + 132), fill=(20, 18, 14, 255))
for tx in range(-42, 48, 18):
    bd.rectangle((bx + tx, by + 108, bx + tx + 11, by + 120), fill=(232, 222, 190, 255))
# gold chest trim
bd.line((bx - 68, by + 240, bx - 22, by + 320), fill=(197, 145, 42, 255), width=8)
bd.line((bx + 68, by + 240, bx + 22, by + 320), fill=(197, 145, 42, 255), width=8)
# glowing cracks
for sx, sy, dx, dy in [(-24, 180, -30, 52), (36, 198, 24, 72), (0, 270, 14, 44)]:
    bd.line((bx + sx, by + sy, bx + sx + dx, by + sy + dy), fill=(78, 220, 210, 170), width=4)
boss = boss.filter(ImageFilter.GaussianBlur(0.8))
im = Image.alpha_composite(im, boss)
d = ImageDraw.Draw(im)

# foreground volleyball
cx, cy, R = 1510, 900, 168
# shadow
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = ImageDraw.Draw(shadow)
sh.ellipse((cx - R + 20, cy + R - 24, cx + R + 20, cy + R + 32), fill=(60, 35, 20, 110))
shadow = shadow.filter(ImageFilter.GaussianBlur(18))
im = Image.alpha_composite(im, shadow)
d = ImageDraw.Draw(im)

d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(246, 238, 218), outline=(38, 28, 22), width=7)
# panels
d.arc((cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4), 198, 342, fill=(42, 126, 162), width=22)
d.arc((cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4), 18, 162, fill=(42, 126, 162), width=22)
d.arc((cx - R + 22, cy - R + 22, cx + R - 22, cy + R - 22), 200, 340, fill=(42, 126, 162), width=7)
d.line((cx, cy - R + 8, cx, cy + R - 8), fill=(154, 143, 124), width=4)
d.line((cx - R + 12, cy, cx + R - 12, cy), fill=(154, 143, 124), width=4)
# highlight
d.arc((cx - R + 34, cy - R + 34, cx + R - 44, cy + R - 64), 190, 280,
      fill=(255, 252, 240), width=12)
# motion lines
for i in range(4):
    off = 30 + i * 26
    d.arc((cx - R - off, cy - R - off, cx + R + off, cy + R + off), 150, 205,
          fill=(255, 255, 255), width=4)

# sparkles
for x, y, s in [(1100, 470, 8), (1660, 560, 6), (1210, 820, 5), (640, 520, 5),
                (830, 380, 7), (1810, 700, 6)]:
    d.line((x - s, y, x + s, y), fill=(255, 244, 196), width=3)
    d.line((x, y - s, x, y + s), fill=(255, 244, 196), width=3)

# left dark panel
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle((64, 94, 1030, 858), radius=44, fill=(12, 25, 38, 172))
panel = panel.filter(ImageFilter.GaussianBlur(2))
im = Image.alpha_composite(im, panel)
d = ImageDraw.Draw(im)

# text helpers
def text(x, y, s, fnt, fill, shadow=True, anchor="la"):
    if shadow:
        d.text((x + 6, y + 7), s, font=fnt, fill=(8, 14, 20), anchor=anchor)
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


# chip
chip = "MINECRAFT · FORGE 1.20.1"
bbox = d.textbbox((0, 0), chip, font=f_chip)
cw = bbox[2] - bbox[0]
d.rounded_rectangle((104, 150, 104 + cw + 52, 212), radius=31, fill=(38, 146, 168))
text(130, 160, chip, f_chip, (244, 252, 248), shadow=False)

text(104, 252, "悠然工艺", f_title, (246, 236, 207))
text(100, 390, "夏日运动祭", f_main, (255, 196, 74))

# orange underline
d.rounded_rectangle((110, 610, 930, 626), radius=8, fill=(232, 99, 54))
text(110, 660, "排球 · 沙滩球场 · 远古冠军 · 夏日料理", f_sub, (246, 247, 236))

# feature tags
tags = ["全新 BOSS", "沙滩排球场", "番茄 / 黄瓜", "6 道夏日料理"]
tx = 108
for tag in tags:
    tw = d.textbbox((0, 0), tag, font=f_tag)[2] - d.textbbox((0, 0), tag, font=f_tag)[0]
    d.rounded_rectangle((tx, 748, tx + tw + 40, 806), radius=29,
                        fill=(240, 232, 207), outline=(38, 28, 22), width=3)
    text(tx + 20, 757, tag, f_tag, (36, 42, 45), shadow=False)
    tx += tw + 56

# logo + brand
logo = Image.open(ROOT / "src/main/resources/serenecraft.png").convert("RGBA").resize((84, 84))
im.paste(logo, (1712, 50), logo)
d = ImageDraw.Draw(im)
text(1448, 58, "SereneCraft", font(FONT_RG, 40), (255, 246, 225))
text(1450, 108, "v1.1 SUMMER UPDATE", font(FONT_MONO, 20), (255, 206, 96))

# footer line
d.line((100, 988, 1820, 988), fill=(255, 236, 190), width=3)
text(100, 1006, "羽毛球 · 篮球 · 排球 · 农场 · 厨房 · 遗迹 · BOSS", f_small, (246, 239, 218))

# subtle vignette
vignette = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vignette)
vd.ellipse((-260, -200, W + 260, H + 200), fill=255)
vignette = vignette.filter(ImageFilter.GaussianBlur(160))
black = Image.new("RGBA", (W, H), (4, 8, 12, 90))
im = Image.composite(im.convert("RGBA"), black, vignette).convert("RGB")

# film grain
px = im.load()
for _ in range(16000):
    x, y = random.randrange(W), random.randrange(H)
    r, g, b = px[x, y]
    n = random.randint(-10, 10)
    px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))

im.save(OUT / "serenecraft_v11_bilibili_cover.png")
print("cover saved", OUT / "serenecraft_v11_bilibili_cover.png", im.size)
