"""Create the Bilibili cover for SereneCraft 1.0 (1920x1080)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"D:\Documents\deepseek-harness\default-workspace\serenecraft")
OUT = ROOT / "promo"
OUT.mkdir(exist_ok=True)
TEX = ROOT / "src/main/resources/assets/serenecraft/textures"

W, H = 1920, 1080
FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

random.seed(10)


def font(path, size):
    return ImageFont.truetype(path, size)


f_chip = font(FONT_BD, 30)
f_small = font(FONT_BD, 34)
f_title = font(FONT_BD, 104)
f_main = font(FONT_BD, 158)
f_sub = font(FONT_BD, 40)
f_tag = font(FONT_BD, 30)

im = Image.new("RGB", (W, H), (20, 30, 40))
d = ImageDraw.Draw(im)

# Warm evening sky.
for y in range(780):
    t = y / 780
    r = int(28 + 202 * t)
    g = int(70 + 120 * t)
    b = int(100 - 18 * t)
    d.line((0, y, W, y), fill=(r, g, b))

# Sun and soft glow.
sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sun)
for radius, alpha in [(300, 14), (220, 24), (150, 38), (98, 110)]:
    sd.ellipse((1490 - radius, 210 - radius, 1490 + radius, 210 + radius),
               fill=(255, 232, 165, alpha))
sun = sun.filter(ImageFilter.GaussianBlur(25))
im = Image.alpha_composite(im.convert("RGBA"), sun)
d = ImageDraw.Draw(im)
d.ellipse((1424, 144, 1556, 276), fill=(255, 241, 190))

# Pixel clouds.
for cx, cy, scale in [(1180, 150, 0.9), (1260, 280, 0.65)]:
    for rect in [(0, 22, 58, 40), (16, 8, 50, 48), (44, 16, 86, 44), (70, 24, 110, 40)]:
        x0, y0, x1, y1 = rect
        d.rectangle((cx + x0 * scale, cy + y0 * scale,
                     cx + x1 * scale, cy + y1 * scale),
                    fill=(255, 242, 222))

# Distant blue-green hills.
d.polygon([(0, 760), (0, 620), (180, 560), (340, 610), (520, 520), (720, 610),
           (900, 545), (1080, 620), (1260, 540), (1460, 610), (1680, 520),
           (1920, 600), (1920, 760)], fill=(54, 92, 82))
d.polygon([(0, 770), (0, 680), (220, 640), (430, 690), (620, 650), (820, 700),
           (1050, 650), (1300, 705), (1560, 640), (1800, 690), (1920, 660),
           (1920, 770)], fill=(58, 112, 74))

# Fields and grass.
for y in range(700, H):
    t = (y - 700) / (H - 700)
    d.line((0, y, W, y), fill=(int(128 - 45 * t), int(148 - 48 * t), int(78 - 26 * t)))

# Wheat rows in the lower right.
for i in range(22):
    x = 760 + i * 62
    d.line((x, 760, x - 60, H), fill=(185, 169, 88), width=3)
for i in range(9):
    y = 820 + i * 30
    d.line((780, y, 1920, y - 10), fill=(156, 152, 82), width=2)

# Cottage: life / kitchen side.
def cottage(x, y, w=230, h=180):
    roof = (68, 48, 38)
    wall = (214, 190, 146)
    beam = (98, 68, 44)
    d.rectangle((x, y + 60, x + w, y + h), fill=wall)
    d.polygon([(x - 24, y + 66), (x + w // 2, y - 8), (x + w + 24, y + 66)],
              fill=roof)
    d.rectangle((x + w // 2 - 22, y + 108, x + w // 2 + 22, y + h),
                fill=(122, 82, 48))
    d.rectangle((x + 28, y + 92, x + 88, y + 142), fill=(255, 190, 96))
    d.rectangle((x + 34, y + 98, x + 82, y + 136), fill=(255, 226, 156))
    d.line((x + 58, y + 98, x + 58, y + 136), fill=beam, width=4)
    d.line((x + 34, y + 118, x + 82, y + 118), fill=beam, width=4)
    d.rectangle((x + w - 58, y + 92, x + w - 20, y + 142), fill=(255, 190, 96))
    # chimney and smoke
    d.rectangle((x + w - 66, y - 18, x + w - 34, y + 34), fill=(96, 70, 54))
    for i, r in enumerate((16, 23, 30, 36)):
        d.ellipse((x + w - 58 - r + i * 6, y - 58 - i * 28 - r,
                   x + w - 58 + r + i * 6, y - 58 - i * 28 + r),
                  fill=(226, 214, 196, 120))


cottage(1120, 560, 250, 175)

# Ancient shrine silhouette: exploration side.
def shrine(x, y):
    stone = (104, 104, 92)
    dark = (56, 60, 54)
    d.rectangle((x, y + 40, x + 26, y + 230), fill=stone)
    d.rectangle((x + 210, y + 40, x + 236, y + 230), fill=stone)
    d.rectangle((x - 22, y + 20, x + 258, y + 52), fill=dark)
    d.rectangle((x - 8, y, x + 244, y + 20), fill=(128, 126, 108))
    d.rectangle((x + 18, y + 70, x + 218, y + 96), fill=dark)
    d.rectangle((x + 90, y + 96, x + 146, y + 230), fill=(32, 34, 30))
    # glowing ancient lantern
    d.rectangle((x + 100, y + 108, x + 136, y + 152), fill=(74, 238, 210))
    d.rectangle((x + 108, y + 116, x + 128, y + 144), fill=(196, 255, 238))
    # steps and moss
    d.rectangle((x - 16, y + 226, x + 252, y + 242), fill=stone)
    d.rectangle((x - 34, y + 242, x + 270, y + 256), fill=(86, 90, 76))
    for vx in (x + 40, x + 190):
        d.line((vx, y + 50, vx + 14, y + 150), fill=(64, 108, 66), width=5)


shrine(1640, 470)

# A warm glow behind the items.
def glow(cx, cy, radius, color, alpha=55):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(layer)
    for r, a in ((radius, alpha // 3), (int(radius * 0.72), alpha // 2),
                 (int(radius * 0.45), alpha)):
        gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (a,))
    return layer.filter(ImageFilter.GaussianBlur(30))


im = Image.alpha_composite(im, glow(1450, 720, 330, (255, 205, 110), 80))
im = Image.alpha_composite(im, glow(1130, 810, 210, (255, 150, 70), 70))
im = Image.alpha_composite(im, glow(1760, 890, 190, (255, 160, 90), 70))
d = ImageDraw.Draw(im)

# Ground shadows for the floating item showcase.
for cx, cy, rx, ry in [(1450, 1010, 240, 34), (1128, 970, 150, 24), (1760, 1020, 150, 24)]:
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(54, 38, 26, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
d = ImageDraw.Draw(im)


def paste_item(name, size, x, y, rotate=0):
    global im, d
    path = TEX / "item" / name
    if not path.exists():
        path = TEX / "block" / name
    item = Image.open(path).convert("RGBA")
    item = item.resize((size, size), Image.NEAREST)
    if rotate:
        item = item.rotate(rotate, expand=True, resample=Image.NEAREST)
    im.paste(item, (x, y), item)
    d = ImageDraw.Draw(im)


# Racket, basketball, shuttlecock and stove.
paste_item("badminton_racket.png", 400, 1250, 560, rotate=-8)
paste_item("basketball.png", 250, 1665, 730)
paste_item("stove_front.png", 210, 1040, 735)

# Pixel sparkles.
for x, y, s in [(1180, 430, 7), (1520, 420, 6), (1810, 610, 6), (1060, 520, 5),
                (1600, 960, 5), (950, 760, 4)]:
    d.line((x - s, y, x + s, y), fill=(255, 246, 202), width=3)
    d.line((x, y - s, x, y + s), fill=(255, 246, 202), width=3)

# Left panel.
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle((64, 92, 1024, 862), radius=44, fill=(14, 28, 36, 188))
panel = panel.filter(ImageFilter.GaussianBlur(2))
im = Image.alpha_composite(im, panel)
d = ImageDraw.Draw(im)


def text(x, y, s, fnt, fill, shadow=True, anchor="la"):
    if shadow:
        d.text((x + 6, y + 7), s, font=fnt, fill=(8, 14, 20), anchor=anchor)
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


# Header chip.
chip = "MINECRAFT · FORGE 1.20.1"
bbox = d.textbbox((0, 0), chip, font=f_chip)
cw = bbox[2] - bbox[0]
d.rounded_rectangle((104, 148, 104 + cw + 52, 210), radius=31, fill=(42, 150, 146))
text(130, 158, chip, f_chip, (244, 252, 248), shadow=False)

text(104, 248, "悠然工艺", f_title, (246, 236, 207))
text(100, 382, "生活游乐场", f_main, (255, 198, 80))

# Orange underline.
d.rounded_rectangle((110, 590, 934, 606), radius=8, fill=(232, 99, 54))
text(110, 636, "羽毛球 · 篮球 · 厨房农耕 · 遗迹探索", f_sub, (246, 247, 236))

# Feature tags.
tags = ["羽毛球 / 篮球", "石灶 / 砧板", "3 种作物", "2 个遗迹"]
tx = 108
for tag in tags:
    tb = d.textbbox((0, 0), tag, font=f_tag)
    tw = tb[2] - tb[0]
    d.rounded_rectangle((tx, 742, tx + tw + 40, 800), radius=29,
                        fill=(240, 232, 207), outline=(38, 28, 22), width=3)
    text(tx + 20, 751, tag, f_tag, (36, 42, 45), shadow=False)
    tx += tw + 54

# Logo and version.
logo = Image.open(ROOT / "src/main/resources/serenecraft.png").convert("RGBA").resize((84, 84))
im.paste(logo, (1712, 48), logo)
d = ImageDraw.Draw(im)
text(1448, 56, "SereneCraft", font(FONT_RG, 40), (255, 246, 225))
text(1450, 106, "v1.0 FIRST RELEASE", font(FONT_MONO, 20), (255, 208, 100))

# Footer.
d.line((100, 986, 1820, 986), fill=(255, 236, 190), width=3)
text(100, 1004, "运动 · 厨房 · 农耕 · 遗迹 · 悠然生活", f_small, (246, 239, 218))

# Vignette.
vignette = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vignette)
vd.ellipse((-260, -200, W + 260, H + 200), fill=255)
vignette = vignette.filter(ImageFilter.GaussianBlur(160))
black = Image.new("RGBA", (W, H), (4, 8, 12, 100))
im = Image.composite(im.convert("RGBA"), black, vignette).convert("RGB")

# Film grain.
px = im.load()
for _ in range(16000):
    x, y = random.randrange(W), random.randrange(H)
    r, g, b = px[x, y]
    n = random.randint(-10, 10)
    px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))

out = OUT / "serenecraft_v10_bilibili_cover.png"
im.save(out)
print("cover saved", out, im.size)
