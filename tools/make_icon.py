from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "promo"
OUT.mkdir(exist_ok=True)

S = 2
W = 1024
N = W * S

CREAM = (234, 217, 166)
CREAM_DARK = (185, 154, 94)
INK = (28, 17, 12)
GREEN_DARK = (18, 55, 48)
GREEN_LIGHT = (44, 104, 82)


def sc(v: float) -> int:
    return int(round(v * S))


def pt(x: float, y: float) -> tuple[int, int]:
    return sc(x), sc(y)


def bb(x0: float, y0: float, x1: float, y1: float) -> tuple[int, int, int, int]:
    return sc(x0), sc(y0), sc(x1), sc(y1)


def vertical_gradient(size: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    t = np.linspace(0.0, 1.0, size)[:, None, None]
    top_arr = np.array(top, dtype=float)[None, None, :]
    bottom_arr = np.array(bottom, dtype=float)[None, None, :]
    rgb = top_arr * (1.0 - t) + bottom_arr * t
    rgb = np.repeat(rgb, size, axis=1).astype(np.uint8)
    alpha = np.full((size, size, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([rgb, alpha], axis=2), "RGBA")


def radial_layer(size: int, center: tuple[float, float], radius: float,
                 inner: tuple[int, int, int], outer: tuple[int, int, int],
                 inner_alpha: int = 255, outer_alpha: int = 255) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2)
    t = np.clip(d / radius, 0.0, 1.0)[..., None]
    inn = np.array(inner, dtype=float)[None, None, :]
    out = np.array(outer, dtype=float)[None, None, :]
    rgb = inn * (1.0 - t) + out * t
    a = (inner_alpha * (1.0 - t) + outer_alpha * t)
    rgba = np.concatenate([rgb, a], axis=2).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def rounded_mask(size: int, box: tuple[int, int, int, int], radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    return mask


def shadow_layer(size: int, shape_draw, blur: int = 24) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shape_draw(ImageDraw.Draw(layer))
    return layer.filter(ImageFilter.GaussianBlur(sc(blur)))


def rotated(points: list[tuple[float, float]], angle: float, origin: tuple[float, float]) -> list[tuple[float, float]]:
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    ox, oy = origin
    out = []
    for x, y in points:
        out.append((ox + x * ca - y * sa, oy + x * sa + y * ca))
    return out


def draw_leaf(draw: ImageDraw.ImageDraw, base: tuple[float, float], tip: tuple[float, float],
              width: float, fill: tuple[int, int, int], outline: tuple[int, int, int],
              vein: tuple[int, int, int]) -> None:
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    n = 28
    side_a = []
    side_b = []
    for i in range(n + 1):
        t = i / n
        bulge = math.sin(math.pi * t) * width * 0.5
        x = bx + dx * t + px * bulge
        y = by + dy * t + py * bulge
        side_a.append((x, y))
        x = bx + dx * t - px * bulge
        y = by + dy * t - py * bulge
        side_b.append((x, y))
    poly = side_a + list(reversed(side_b))
    draw.polygon([pt(x, y) for x, y in poly], fill=fill, outline=outline, width=sc(6))
    # central vein and a few side veins
    draw.line([pt(bx, by), pt(tx, ty)], fill=vein, width=sc(6))
    for t in (0.28, 0.48, 0.68):
        cx = bx + dx * t
        cy = by + dy * t
        for sign in (-1, 1):
            ex = cx + px * sign * math.sin(math.pi * t) * width * 0.42
            ey = cy + py * sign * math.sin(math.pi * t) * width * 0.42
            draw.line([pt(cx, cy), pt(ex, ey)], fill=vein, width=sc(3))


def draw_ball(img: Image.Image) -> None:
    cx, cy, r = 500, 552, 220
    # shadow
    sh = shadow_layer(N, lambda d: d.ellipse(bb(cx - r * 0.95, cy + r * 0.75, cx + r * 0.95, cy + r * 1.12),
                                             fill=(0, 0, 0, 150)), blur=26)
    img.alpha_composite(sh)

    # sphere gradient, light from upper-left
    ball_layer = radial_layer(N, (sc(cx - 55), sc(cy - 75)), sc(r * 1.48),
                              (250, 160, 62), (155, 51, 14), 255, 255)
    mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(mask).ellipse(bb(cx - r, cy - r, cx + r, cy + r), fill=255)
    ball_layer.putalpha(mask)
    img.alpha_composite(ball_layer)

    # pebbled leather texture
    import random
    rng = random.Random(11)
    pebbles = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pebbles)
    for _ in range(900):
        angle = rng.random() * math.tau
        dist = math.sqrt(rng.random()) * r * 0.94
        x = cx + math.cos(angle) * dist
        y = cy + math.sin(angle) * dist
        rad = rng.uniform(1.2, 3.1)
        pd.ellipse(bb(x - rad, y - rad, x + rad, y + rad), fill=(60, 24, 10, rng.randint(18, 40)))
    pebbles.putalpha(Image.composite(pebbles.getchannel("A"), Image.new("L", (N, N), 0), mask))
    img.alpha_composite(pebbles)

    seams = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seams)
    seam = (35, 17, 10, 255)
    sw = sc(15)
    # vertical seam with a gentle bend
    pts = []
    for i in range(41):
        t = i / 40
        x = cx + 38 * math.sin(math.pi * t)
        y = cy - r + 2 * r * t
        pts.append(pt(x, y))
    sd.line(pts, fill=seam, width=sw, joint="curve")
    # horizontal seam
    pts = []
    for i in range(41):
        t = i / 40
        x = cx - r + 2 * r * t
        y = cy + 30 * math.sin(math.pi * t)
        pts.append(pt(x, y))
    sd.line(pts, fill=seam, width=sw, joint="curve")
    # two side seams
    for side in (-1, 1):
        pts = []
        for i in range(33):
            t = i / 32
            x = cx + side * (135 + 48 * math.sin(math.pi * t))
            y = cy - r * 0.92 + 1.84 * r * t
            pts.append(pt(x, y))
        sd.line(pts, fill=seam, width=sc(12), joint="curve")
    seams.putalpha(Image.composite(seams.getchannel("A"), Image.new("L", (N, N), 0), mask))
    img.alpha_composite(seams)

    d = ImageDraw.Draw(img)
    # rim
    d.ellipse(bb(cx - r, cy - r, cx + r, cy + r), outline=(56, 27, 13, 255), width=sc(16))

    # glossy highlight
    hl = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.ellipse(bb(cx - 165, cy - 180, cx - 45, cy - 100), fill=(255, 235, 200, 85))
    hd.ellipse(bb(cx - 130, cy - 162, cx - 82, cy - 128), fill=(255, 250, 235, 110))
    hl = hl.filter(ImageFilter.GaussianBlur(sc(18)))
    hl.putalpha(Image.composite(hl.getchannel("A"), Image.new("L", (N, N), 0), mask))
    img.alpha_composite(hl)


def draw_wheat(img: Image.Image) -> None:
    # shadow
    sh = shadow_layer(N, lambda d: d.line([pt(255, 850), pt(185, 490)], fill=(0, 0, 0, 90), width=sc(26)), blur=18)
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    stem = []
    for i in range(31):
        t = i / 30
        x = 245 - 55 * t + 18 * math.sin(math.pi * t)
        y = 855 - 365 * t
        stem.append(pt(x, y))
    d.line(stem, fill=(25, 66, 36, 255), width=sc(12))
    d.line(stem, fill=(157, 174, 91, 255), width=sc(6))

    # grain clusters
    for i, t in enumerate((0.34, 0.46, 0.58, 0.70, 0.82)):
        bx = 245 - 55 * t + 18 * math.sin(math.pi * t)
        by = 855 - 365 * t
        for side in (-1, 1):
            gx = bx + side * 25
            gy = by - 12
            grain = rotated([(-11, 0), (0, -17), (12, 0), (0, 15)], side * 22, (gx, gy))
            d.polygon([pt(x, y) for x, y in grain], fill=(226, 190, 105, 255), outline=(109, 81, 40, 255), width=sc(3))
            d.line([pt(gx, gy - 12), pt(gx + side * 18, gy - 42)], fill=(198, 160, 85, 220), width=sc(2))
        # top grain
        gx = bx
        gy = by - 30
        grain = rotated([(-9, 0), (0, -17), (10, 0), (0, 16)], 0, (gx, gy))
        d.polygon([pt(x, y) for x, y in grain], fill=(233, 199, 116, 255), outline=(109, 81, 40, 255), width=sc(3))
        d.line([pt(gx, gy - 14), pt(gx, gy - 44)], fill=(198, 160, 85, 220), width=sc(2))

    # base leaves
    draw_leaf(d, (247, 842), (166, 770), 58, (80, 141, 67, 255), (27, 66, 37, 255), (176, 211, 133, 255))
    draw_leaf(d, (247, 850), (330, 795), 50, (101, 166, 77, 255), (28, 69, 39, 255), (190, 220, 145, 255))


def draw_shuttlecock(img: Image.Image) -> None:
    angle = -18
    origin = (846, 342)
    cork_r = 35

    def transform(points):
        return [pt(x, y) for x, y in rotated(points, angle, origin)]

    # shadow
    sh = shadow_layer(N, lambda d: d.ellipse(bb(710, 330, 920, 470), fill=(0, 0, 0, 80)), blur=28)
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    # feather skirt (local coords, cork at 0,0, skirt toward -x)
    skirt = [(-18, -38), (-138, -92), (-196, -18), (-158, 68), (-18, 40)]
    d.polygon(transform(skirt), fill=(247, 239, 218, 255), outline=(54, 39, 23, 255), width=sc(6))
    # feather rib lines
    for y in (-55, -25, 8, 38):
        d.line(transform([(-25, 0), (-178, y)]), fill=(122, 97, 62, 255), width=sc(3))
    # inner band
    d.line(transform([(-20, -36), (-20, 38)]), fill=(177, 145, 91, 255), width=sc(7))
    # cork
    bob = bb(origin[0] - cork_r, origin[1] - cork_r, origin[0] + cork_r, origin[1] + cork_r)
    d.ellipse(bob, fill=(219, 196, 152, 255), outline=(54, 39, 23, 255), width=sc(6))
    d.arc(bob, 200, 340, fill=(151, 120, 71, 255), width=sc(4))

    # small motion strokes
    for off, length in ((0, 58), (18, 38), (34, 26)):
        x0 = 902 + off
        y0 = 285 + off * 0.6
        d.line([pt(x0, y0), pt(x0 + length, y0 - length * 0.55)], fill=(234, 217, 166, 150), width=sc(4))


def make_icon() -> Image.Image:
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    # backdrop
    bg = vertical_gradient(N, GREEN_DARK, (8, 25, 24))
    mask = rounded_mask(N, bb(30, 30, 994, 994), sc(216))
    img.paste(bg, (0, 0), mask)

    # soft glow behind the mark
    glow = radial_layer(N, (sc(512), sc(520)), sc(560), (64, 126, 96), (16, 54, 48), 110, 0)
    glow.putalpha(Image.composite(glow.getchannel("A"), Image.new("L", (N, N), 0), mask))
    img.alpha_composite(glow)

    # subtle court arc
    court = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    cd = ImageDraw.Draw(court)
    cd.arc(bb(90, 690, 934, 1350), 180, 360, fill=(234, 217, 166, 34), width=sc(5))
    cd.arc(bb(235, 780, 789, 1240), 180, 360, fill=(234, 217, 166, 22), width=sc(3))
    cd.line([pt(512, 760), pt(512, 990)], fill=(234, 217, 166, 22), width=sc(3))
    court.putalpha(Image.composite(court.getchannel("A"), Image.new("L", (N, N), 0), mask))
    img.alpha_composite(court)

    draw_ball(img)
    draw_wheat(img)
    draw_shuttlecock(img)

    # border
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(bb(30, 30, 994, 994), radius=sc(216), outline=CREAM + (255,), width=sc(14))
    d.rounded_rectangle(bb(52, 52, 972, 972), radius=sc(198), outline=CREAM_DARK + (150,), width=sc(2))

    # tiny corner accents
    for x, y in ((92, 92), (932, 92), (92, 932), (932, 932)):
        d.ellipse(bb(x - 5, y - 5, x + 5, y + 5), fill=CREAM + (120,))

    return img.resize((W, W), Image.LANCZOS)


def make_social(icon: Image.Image) -> Image.Image:
    w, h = 1280, 640
    ss = 2
    size = (w * ss, h * ss)
    img = Image.new("RGBA", size, (0, 0, 0, 0))

    # background
    top = np.array((24, 68, 59), dtype=float)
    bottom = np.array((8, 24, 23), dtype=float)
    t = np.linspace(0.0, 1.0, size[1])[:, None, None]
    rgb = (top[None, None, :] * (1.0 - t) + bottom[None, None, :] * t)
    rgb = np.repeat(rgb, size[0], axis=1).astype(np.uint8)
    bg = Image.fromarray(np.concatenate([rgb, np.full((size[1], size[0], 1), 255, dtype=np.uint8)], axis=2), "RGBA")
    img.alpha_composite(bg)

    # decorative arcs
    d = ImageDraw.Draw(img)
    d.arc((900, 110, 1780, 990), 110, 310, fill=(234, 217, 166, 30), width=8)
    d.arc((980, 190, 1700, 910), 110, 310, fill=(234, 217, 166, 18), width=4)
    for x, y, r in ((1050, 150, 4), (1145, 220, 3), (1090, 470, 3), (920, 520, 4)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(234, 217, 166, 90))

    # icon
    icon_size = 460
    icon = icon.resize((icon_size * ss, icon_size * ss), Image.LANCZOS)
    shadow = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((84 * ss, 106 * ss, (84 + icon_size) * ss, (106 + icon_size) * ss),
                                             radius=90 * ss, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24 * ss))
    img.alpha_composite(shadow)
    img.alpha_composite(icon, (84 * ss, 96 * ss))

    # text
    def font(name: str, px: int):
        return ImageFont.truetype(f"C:/Windows/Fonts/{name}", px * ss)

    title_font = font("segoeuib.ttf", 92)
    sub_font = font("segoeui.ttf", 30)
    tag_font = font("segoeuib.ttf", 22)

    d = ImageDraw.Draw(img)
    d.text((600 * ss, 165 * ss), "SereneCraft", font=title_font, fill=CREAM + (255,), anchor="ls")
    d.text((604 * ss, 225 * ss), "A cozy Forge 1.20.1 expansion", font=sub_font, fill=(216, 226, 207, 230), anchor="ls")

    tags = ["SPORTS", "COOKING", "FARMING", "EXPLORATION"]
    tag_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tag_layer)
    x = 604
    y = 385
    for tag in tags:
        bbox = td.textbbox((0, 0), tag, font=tag_font)
        tw = bbox[2] - bbox[0]
        td.rounded_rectangle((x * ss, y * ss, (x + tw / ss + 34) * ss, (y + 46) * ss),
                             radius=23 * ss, fill=(234, 217, 166, 22), outline=(234, 217, 166, 100), width=2 * ss)
        td.text(((x + 17) * ss, (y + 12) * ss), tag, font=tag_font, fill=CREAM + (230,))
        x += tw / ss + 52
    img.alpha_composite(tag_layer)

    d.line((600 * ss, 330 * ss, 1180 * ss, 330 * ss), fill=(234, 217, 166, 80), width=2 * ss)

    return img.resize((w, h), Image.LANCZOS)


def main() -> None:
    icon = make_icon()
    icon.save(OUT / "serenecraft_icon_1024.png")
    icon.resize((512, 512), Image.LANCZOS).save(OUT / "serenecraft_icon_512.png")
    icon.resize((128, 128), Image.LANCZOS).save(OUT / "serenecraft_icon_128.png")
    make_social(icon).save(OUT / "serenecraft_github_social.png")
    print("icon saved", OUT / "serenecraft_icon_1024.png")


if __name__ == "__main__":
    main()
