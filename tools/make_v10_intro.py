"""Render the SereneCraft 1.0 intro video (Bilibili opening).

Outputs 1920x1080 H.264 MP4. Requires a local ffmpeg binary; pass --ffmpeg.
Without it the script writes a PNG sequence instead, which ffmpeg can encode later.
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "src" / "main" / "resources" / "assets" / "serenecraft" / "textures"
LOGO = ROOT / "src" / "main" / "resources" / "serenecraft.png"
OUT = ROOT / "promo"

W, H = 1920, 1080
FPS = 30
DURATION = 8.0
TOTAL = int(round(FPS * DURATION))

FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

CREAM = (246, 236, 207)
ORANGE = (255, 198, 80)
ACCENT = (232, 99, 54)
TEAL = (42, 150, 146)

random.seed(7)


# ---------------------------------------------------------------- easing


def clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp01(t)
    return t ** 3


def ease_out_back(t: float, overshoot: float = 1.5) -> float:
    t = clamp01(t)
    c = overshoot
    return 1.0 + (c + 1.0) * (t - 1.0) ** 3 + c * (t - 1.0) ** 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp01((x - edge0) / (edge1 - edge0)) if edge1 > edge0 else (1.0 if x >= edge1 else 0.0)
    return t * t * (3.0 - 2.0 * t)


def seg(t: float, start: float, end: float) -> float:
    """Normalized progress of t inside [start, end]."""
    if end <= start:
        return 1.0 if t >= end else 0.0
    return clamp01((t - start) / (end - start))


# ---------------------------------------------------------------- assets


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def load_tex(name: str) -> Image.Image:
    path = TEX / "item" / name
    if not path.exists():
        path = TEX / "block" / name
    return Image.open(path).convert("RGBA")


def glow_layer(cx: float, cy: float, radius: float, color: tuple[int, int, int],
               alpha: int, blur: int = 34) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r, a in ((radius, max(1, alpha // 4)), (radius * 0.7, alpha // 2), (radius * 0.42, alpha)):
        r = int(r)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (int(a),))
    return layer.filter(ImageFilter.GaussianBlur(blur))


class Scene:
    """Pre-rendered static layers, composited per frame with offsets."""

    def __init__(self) -> None:
        self.sky = self._build_sky()
        self.land = self._build_land()
        self.vignette = self._build_vignette()
        self.grain = self._build_grain()
        self.f_title = load_font(FONT_BD, 168)
        self.f_sub = load_font(FONT_BD, 66)
        self.f_chip = load_font(FONT_BD, 30)
        self.f_tag = load_font(FONT_BD, 30)
        self.f_small = load_font(FONT_BD, 34)
        self.f_mono = load_font(FONT_MONO, 22)
        self.f_mono_big = load_font(FONT_MONO, 94)
        self.ctx_font = load_font(FONT_RG, 40)

    # --- static layers -------------------------------------------------

    def _build_sky(self) -> Image.Image:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # dusk gradient, deep teal at the top fading into amber at the horizon
        for y in range(0, H):
            t = clamp01(y / 900.0)
            r = int(lerp(18, 246, t ** 1.25))
            g = int(lerp(46, 168, t ** 1.1))
            b = int(lerp(66, 104, t ** 0.85))
            d.line((0, y, W, y), fill=(r, g, b, 255))

        # sun with layered bloom
        sun_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sun_layer)
        for radius, alpha in ((420, 16), (300, 26), (200, 40), (120, 120)):
            sd.ellipse((1430 - radius, 300 - radius, 1430 + radius, 300 + radius),
                       fill=(255, 236, 176, alpha))
        im = Image.alpha_composite(im, sun_layer.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(im)
        d.ellipse((1352, 222, 1508, 378), fill=(255, 244, 200, 255))

        # far clouds
        for cx, cy, scale in ((1120, 190, 1.0), (1290, 300, 0.68), (880, 150, 0.55)):
            for x0, y0, x1, y1 in ((0, 22, 58, 40), (16, 8, 50, 48), (44, 16, 86, 44), (70, 24, 110, 40)):
                d.rectangle((cx + x0 * scale, cy + y0 * scale, cx + x1 * scale, cy + y1 * scale),
                            fill=(255, 243, 224, 210))

        # distant hills
        d.polygon([(0, 800), (0, 640), (180, 578), (340, 628), (520, 536), (720, 628),
                   (900, 560), (1080, 636), (1260, 554), (1460, 626), (1680, 534),
                   (1920, 616), (1920, 800)], fill=(46, 82, 76, 255))
        d.polygon([(0, 812), (0, 700), (220, 658), (430, 708), (620, 668), (820, 718),
                   (1050, 668), (1300, 722), (1560, 656), (1800, 706), (1920, 676),
                   (1920, 812)], fill=(52, 100, 70, 255))
        return im

    def _build_land(self) -> Image.Image:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)

        # grass / field band
        for y in range(760, H):
            t = (y - 760) / (H - 760)
            d.line((0, y, W, y), fill=(int(lerp(122, 74, t)), int(lerp(142, 96, t)),
                                       int(lerp(74, 52, t)), 255))

        # furrow lines receding to the horizon
        for i in range(26):
            x = 700 + i * 56
            d.line((x, 780, x - 74, H), fill=(92, 112, 62, 150), width=3)
        for i in range(9):
            y = 826 + i * 30
            d.line((720, y, W, y - 12), fill=(104, 120, 66, 120), width=2)

        # cottage, warm windows
        cx, cy, cw, ch = 1024, 590, 250, 176
        d.rectangle((cx, cy + 60, cx + cw, cy + ch), fill=(214, 190, 146, 255))
        d.polygon([(cx - 24, cy + 66), (cx + cw // 2, cy - 10), (cx + cw + 24, cy + 66)],
                  fill=(68, 48, 38, 255))
        d.rectangle((cx + cw // 2 - 22, cy + 108, cx + cw // 2 + 22, cy + ch), fill=(122, 82, 48, 255))
        for wx in (cx + 28, cx + cw - 58):
            d.rectangle((wx, cy + 92, wx + 50, cy + 142), fill=(255, 196, 104, 255))
            d.rectangle((wx + 6, cy + 98, wx + 44, cy + 136), fill=(255, 230, 164, 255))
        d.rectangle((cx + cw - 66, cy - 18, cx + cw - 34, cy + 34), fill=(96, 70, 54, 255))
        for i, r in enumerate((14, 21, 28)):
            d.ellipse((cx + cw - 58 - r + i * 6, cy - 56 - i * 26 - r,
                       cx + cw - 58 + r + i * 6, cy - 56 - i * 26 + r),
                      fill=(226, 214, 196, 110))

        # ancient shrine
        sx, sy = 1600, 500
        stone, dark = (104, 104, 92, 255), (56, 60, 54, 255)
        d.rectangle((sx, sy + 40, sx + 26, sy + 230), fill=stone)
        d.rectangle((sx + 210, sy + 40, sx + 236, sy + 230), fill=stone)
        d.rectangle((sx - 22, sy + 20, sx + 258, sy + 52), fill=dark)
        d.rectangle((sx - 8, sy, sx + 244, sy + 20), fill=(128, 126, 108, 255))
        d.rectangle((sx + 18, sy + 70, sx + 218, sy + 96), fill=dark)
        d.rectangle((sx + 90, sy + 96, sx + 146, sy + 230), fill=(32, 34, 30, 255))
        d.rectangle((sx + 100, sy + 108, sx + 136, sy + 152), fill=(74, 238, 210, 255))
        d.rectangle((sx + 108, sy + 116, sx + 128, sy + 144), fill=(206, 255, 240, 255))
        d.rectangle((sx - 16, sy + 226, sx + 252, sy + 242), fill=stone)
        d.rectangle((sx - 34, sy + 242, sx + 270, sy + 256), fill=(86, 90, 76, 255))

        # ground shadows for the floating items
        for gx, gy, rx, ry in ((1400, 1014, 250, 34), (1090, 986, 150, 24), (1740, 1020, 150, 24)):
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse((gx - rx, gy - ry, gx + rx, gy + ry), fill=(48, 32, 22, 120))
            im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
        return im

    def _build_vignette(self) -> Image.Image:
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse((-280, -220, W + 280, H + 220), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(170))
        black = Image.new("RGBA", (W, H), (4, 8, 12, 110))
        return black, mask  # type: ignore[return-value]

    def _build_grain(self) -> list[Image.Image]:
        frames = []
        for seed in range(6):
            rng = random.Random(1000 + seed)
            noise = Image.new("L", (W // 2, H // 2), 0)
            px = noise.load()
            for _ in range(24000):
                x = rng.randrange(W // 2)
                y = rng.randrange(H // 2)
                px[x, y] = rng.randint(0, 255)
            noise = noise.resize((W, H), Image.NEAREST).filter(ImageFilter.GaussianBlur(0.6))
            layer = Image.new("RGBA", (W, H), (255, 255, 255, 0))
            layer.putalpha(noise.point(lambda v: int(abs(v - 128) * 0.10)))
            frames.append(layer)
        return frames

    # --- dynamic pieces -------------------------------------------------

    def paste_item(self, base: Image.Image, name: str, size: float, x: float, y: float,
                   rotate: float = 0.0, alpha: int = 255) -> None:
        item = load_tex(name).resize((max(1, int(size)), max(1, int(size))), Image.NEAREST)
        if abs(rotate) > 0.05:
            item = item.rotate(rotate, expand=True, resample=Image.BICUBIC)
        if alpha < 255:
            a = item.getchannel("A").point(lambda v: int(v * alpha / 255))
            item.putalpha(a)
        base.alpha_composite(item, (int(x), int(y)))


def draw_text_with_shadow(d: ImageDraw.ImageDraw, xy: tuple[float, float], s: str,
                          fnt: ImageFont.FreeTypeFont, fill, shadow=True, anchor="la") -> None:
    x, y = xy
    if shadow:
        d.text((x + 6, y + 7), s, font=fnt, fill=(8, 14, 20, 220), anchor=anchor)
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


def text_layer(scene: Scene, s: str, fnt: ImageFont.FreeTypeFont, fill, pos: tuple[float, float],
               alpha: int, shadow=True) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_text_with_shadow(d, pos, s, fnt, fill + (255,), shadow=shadow)
    if alpha < 255:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha / 255)))
    return layer


# ---------------------------------------------------------------- frame


def render_frame(scene: Scene, i: int) -> Image.Image:
    t = i / FPS

    # camera settle: land slides up, everything breathes very slightly
    land_off = int(round(lerp(150, 0, ease_out_cubic(seg(t, 0.15, 1.85)))))
    zoom = 1.0 + 0.02 * math.sin(math.pi * clamp01(t / DURATION))

    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    frame.alpha_composite(scene.sky)
    frame.alpha_composite(scene.land, (0, land_off))

    # horizon glow pulsing behind the title
    pulse = 0.5 + 0.5 * math.sin(t * 1.7)
    frame.alpha_composite(glow_layer(1420, 760, 320, (255, 205, 110), int(60 + 40 * pulse)))
    frame.alpha_composite(glow_layer(1120, 840, 210, (255, 150, 70), int(50 + 25 * pulse)))

    # ---- title: 悠然工艺 pops in char by char
    chars = "悠然工艺"
    fnt = scene.f_title
    total_w = sum(ImageDraw.Draw(Image.new("RGBA", (4, 4))).textlength(c, font=fnt) for c in chars)
    start_x = 128.0
    cx = start_x
    for idx, ch in enumerate(chars):
        local = seg(t, 1.55 + idx * 0.13, 1.95 + idx * 0.13)
        if local <= 0.0:
            cx += ImageDraw.Draw(Image.new("RGBA", (4, 4))).textlength(ch, font=fnt)
            continue
        e = ease_out_back(local, 1.7)
        a = int(255 * clamp01(local * 1.6))
        y = 262 - 46 * (1.0 - e)
        frame.alpha_composite(text_layer(scene, ch, fnt, CREAM, (cx, y), a))
        cx += ImageDraw.Draw(Image.new("RGBA", (4, 4))).textlength(ch, font=fnt)

    # ---- subtitle: 生活游乐场
    sub_local = seg(t, 2.35, 2.95)
    if sub_local > 0:
        e = ease_out_cubic(sub_local)
        a = int(255 * sub_local)
        y = 496 + 40 * (1.0 - e)
        frame.alpha_composite(text_layer(scene, "生活游乐场", scene.f_sub, ORANGE, (132, y), a))

    # ---- accent underline sweep
    line_local = seg(t, 2.7, 3.35)
    if line_local > 0:
        w = int(760 * ease_out_cubic(line_local))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((132, 608, 132 + w, 624), radius=8, fill=ACCENT + (255,))
        frame.alpha_composite(layer)

    # ---- feature line
    feat_local = seg(t, 3.1, 3.7)
    if feat_local > 0:
        a = int(255 * feat_local)
        y = 656 + 22 * (1.0 - ease_out_cubic(feat_local))
        frame.alpha_composite(
            text_layer(scene, "羽毛球 · 篮球 · 厨房农耕 · 遗迹探索", scene.f_small, (246, 247, 236),
                       (132, y), a))

    # ---- items fly in and bob
    bob = math.sin(t * 2.4) * 8
    items = (
        ("badminton_racket.png", 380, 1290, 560 + bob * 0.6, -8, 3.35),
        ("basketball.png", 216, 1690, 748 - bob, 0, 3.75),
        ("stove_front.png", 200, 1046, 748 + bob * 0.8, 0, 4.05),
    )
    for name, size, x, y, rot, t0 in items:
        local = seg(t, t0, t0 + 0.65)
        if local <= 0:
            continue
        e = ease_out_back(local, 1.4)
        a = int(255 * clamp01(local * 1.5))
        scale = size * (0.55 + 0.45 * e)
        dy = (1.0 - e) * 90
        rot_now = rot * e
        frame.alpha_composite(glow_layer(x + size * 0.42, y + size * 0.42, size * 0.62,
                                         (255, 200, 120), int(70 * local)))
        scene.paste_item(frame, name, scale, x + (size - scale) / 2, y + dy + (size - scale) / 2,
                         rotate=rot_now, alpha=a)

    # ---- chips row
    tags = ["羽毛球 / 篮球", "石灶 / 砧板", "3 种作物", "2 个遗迹"]
    tx = 134.0
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    for idx, tag in enumerate(tags):
        local = seg(t, 3.75 + idx * 0.09, 4.2 + idx * 0.09)
        tw = tmp.textlength(tag, font=scene.f_tag)
        if local > 0:
            e = ease_out_cubic(local)
            a = int(255 * local)
            yy = 772 + 26 * (1.0 - e)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle((tx, yy, tx + tw + 40, yy + 58), radius=29,
                                fill=(240, 232, 207, a), outline=(38, 28, 22, a), width=3)
            frame.alpha_composite(layer)
            frame.alpha_composite(text_layer(scene, tag, scene.f_tag, (36, 42, 45),
                                             (tx + 20, yy + 9), a, shadow=False))
        tx += tw + 54

    # ---- top chip and logo
    chip_local = seg(t, 3.9, 4.4)
    if chip_local > 0:
        a = int(255 * chip_local)
        chip = "MINECRAFT · FORGE 1.20.1"
        cw = tmp.textlength(chip, font=scene.f_chip)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((132, 150, 132 + cw + 52, 212), radius=31, fill=TEAL + (a,))
        frame.alpha_composite(layer)
        frame.alpha_composite(text_layer(scene, chip, scene.f_chip, (244, 252, 248),
                                         (158, 160), a, shadow=False))

    logo_local = seg(t, 4.25, 4.8)
    if logo_local > 0:
        a = int(255 * logo_local)
        size = int(84 * (0.7 + 0.3 * ease_out_back(logo_local, 1.4)))
        logo = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
        if a < 255:
            logo.putalpha(logo.getchannel("A").point(lambda v: int(v * a / 255)))
        frame.alpha_composite(logo, (1712, 48))
        frame.alpha_composite(text_layer(scene, "SereneCraft", scene.ctx_font, (255, 246, 225),
                                         (1448, 56), a))
        frame.alpha_composite(text_layer(scene, "v1.0 FIRST RELEASE", scene.f_mono, ORANGE,
                                         (1450, 108), a))

    # ---- footer
    foot_local = seg(t, 4.4, 5.0)
    if foot_local > 0:
        a = int(255 * foot_local)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.line((128, 986, 1792, 986), fill=(255, 236, 190, int(a * 0.7)), width=3)
        frame.alpha_composite(layer)
        frame.alpha_composite(
            text_layer(scene, "运动 · 厨房 · 农耕 · 遗迹 · 悠然生活", scene.f_small,
                       (246, 239, 218), (128, 1004), a))

    # ---- light sweep across the title
    sweep = seg(t, 5.0, 5.9)
    if 0.0 < sweep < 1.0:
        x = lerp(900, 1900, ease_out_cubic(sweep))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon([(x - 130, 120), (x + 40, 120), (x - 90, 700), (x - 260, 700)],
                   fill=(255, 244, 214, 46))
        frame.alpha_composite(layer.filter(ImageFilter.GaussianBlur(16)))

    # ---- sparkles
    rng = random.Random(90 + (i // 3))
    for _ in range(7):
        sx = rng.randrange(900, 1860)
        sy = rng.randrange(380, 1000)
        s = rng.randint(4, 9)
        a = rng.randint(120, 230)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.line((sx - s, sy, sx + s, sy), fill=(255, 246, 202, a), width=3)
        ld.line((sx, sy - s, sx, sy + s), fill=(255, 246, 202, a), width=3)
        frame.alpha_composite(layer)

    # ---- post: vignette, grain, fades, camera
    black, mask = scene.vignette
    frame = Image.composite(frame, black, mask)
    frame.alpha_composite(scene.grain[i % len(scene.grain)])

    if zoom != 1.0:
        w2, h2 = int(W / zoom), int(H / zoom)
        x0, y0 = (W - w2) // 2, (H - h2) // 2
        frame = frame.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.BILINEAR)

    out = frame.convert("RGB")

    # fade in from black
    fin = seg(t, 0.0, 0.55)
    if fin < 1.0:
        out = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), out, ease_out_cubic(fin))

    # final card: dim everything, hold on the logo
    end = seg(t, 7.25, 8.0)
    if end > 0:
        dim = Image.new("RGB", (W, H), (6, 12, 14))
        out = Image.blend(out, dim, 0.82 * ease_in_cubic(end))
        card_a = int(255 * smoothstep(0.0, 0.55, end))
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        logo = Image.open(LOGO).convert("RGBA").resize((150, 150), Image.LANCZOS)
        card.alpha_composite(logo, (885, 380))
        f_big = load_font(FONT_BD, 76)
        f_small2 = load_font(FONT_MONO, 26)
        d.text((960, 566), "悠然工艺", font=f_big, fill=CREAM + (255,), anchor="ma")
        d.text((960, 668), "S E R E N E C R A F T   ·   1 . 0 . 0", font=f_small2,
               fill=ORANGE + (255,), anchor="ma")
        card.putalpha(card.getchannel("A").point(lambda v: int(v * card_a / 255)))
        out = Image.alpha_composite(out.convert("RGBA"), card).convert("RGB")

    return out


# ---------------------------------------------------------------- audio


def build_audio(path: Path) -> None:
    """Soft pad + three accent hits, written as a 16-bit stereo WAV."""
    import struct
    import wave

    import numpy as np

    sr = 48000
    n = int(sr * DURATION)
    t = np.arange(n) / sr

    def env_adsr(length: int, a: float, d: float, s: float, r: float) -> np.ndarray:
        e = np.ones(length)
        ai, di, ri = int(a * sr), int(d * sr), int(r * sr)
        si = max(0, length - ai - di - ri)
        parts = []
        if ai:
            parts.append(np.linspace(0.0, 1.0, ai) ** 2)
        if di:
            parts.append(np.linspace(1.0, s, di) ** 1.5)
        parts.append(np.full(si, s))
        if ri:
            parts.append(np.linspace(s, 0.0, ri) ** 2)
        e = np.concatenate(parts)[:length]
        if e.size < length:
            e = np.pad(e, (0, length - e.size))
        return e

    mix = np.zeros(n)

    # warm pad: A minor-ish stack, slow swell
    for freq, amp in ((110.0, 0.16), (164.8, 0.12), (220.0, 0.10), (329.6, 0.06)):
        vib = 1.0 + 0.0015 * np.sin(2 * np.pi * 4.5 * t)
        wave_ = np.sin(2 * np.pi * freq * t * vib) + 0.32 * np.sin(2 * np.pi * freq * 2 * t)
        mix += amp * wave_ * np.clip(t / 1.6, 0, 1) * np.clip((DURATION - t) / 1.2, 0, 1)

    # soft heartbeat pulse
    for start in (0.35, 0.75, 1.15, 3.35, 3.75, 4.05):
        i0 = int(start * sr)
        length = int(0.42 * sr)
        if i0 + length >= n:
            continue
        tt = np.arange(length) / sr
        tone = np.sin(2 * np.pi * 58.0 * tt) * np.exp(-tt * 9.0)
        mix[i0:i0 + length] += 0.30 * tone

    # accent hits: title pop, item landings, light sweep
    for start, freq, amp, dur in ((1.55, 528.0, 0.20, 0.5), (2.35, 660.0, 0.18, 0.6),
                                  (3.35, 392.0, 0.16, 0.4), (3.75, 528.0, 0.14, 0.4),
                                  (4.05, 587.0, 0.14, 0.45), (5.0, 784.0, 0.12, 0.9)):
        i0 = int(start * sr)
        length = int(dur * sr)
        if i0 + length >= n:
            continue
        tt = np.arange(length) / sr
        tone = (np.sin(2 * np.pi * freq * tt) + 0.4 * np.sin(2 * np.pi * freq * 2 * tt))
        mix[i0:i0 + length] += amp * tone * np.exp(-tt * 4.2)

    # gentle low-pass by averaging, to keep it soft
    kernel = np.ones(9) / 9.0
    mix = np.convolve(mix, kernel, mode="same")

    # final fade out
    mix *= np.clip((DURATION - t) / 0.9, 0, 1)
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix / peak * 0.72

    left = (mix * 32767).astype(np.int16)
    right = (np.roll(mix, 90) * 32767 * 0.96).astype(np.int16)
    stereo = np.stack([left, right], axis=1).reshape(-1)

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


# ---------------------------------------------------------------- encode


def encode(ffmpeg: Path, frames: list[Image.Image] | None, png_dir: Path | None,
           audio: Path, out: Path) -> None:
    cmd = [str(ffmpeg), "-y", "-hide_banner", "-loglevel", "warning"]
    if frames is not None:
        cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    else:
        cmd += ["-framerate", str(FPS), "-i", str(png_dir / "frame_%04d.png")]
    assert audio.exists()
    cmd += ["-i", str(audio),
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE if frames is not None else None)
    if frames is not None:
        assert proc.stdin is not None
        try:
            for f in frames:
                proc.stdin.write(f.tobytes())
        finally:
            proc.stdin.close()
    code = proc.wait()
    if code != 0:
        raise SystemExit(f"ffmpeg failed with code {code}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ffmpeg", default="", help="path to ffmpeg.exe")
    parser.add_argument("--png-dir", default="", help="write PNG frames here instead of encoding")
    parser.add_argument("--out", default=str(OUT / "serenecraft_v10_intro.mp4"))
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    print("building layers...")
    scene = Scene()

    audio = OUT / "serenecraft_v10_intro.wav"
    print("building audio...")
    build_audio(audio)

    if args.png_dir:
        png_dir = Path(args.png_dir)
        png_dir.mkdir(parents=True, exist_ok=True)
        for i in range(TOTAL):
            render_frame(scene, i).save(png_dir / f"frame_{i:04d}.png")
            if i % 30 == 0:
                print(f"  frame {i}/{TOTAL}")
        print("frames written to", png_dir)
        return 0

    if not args.ffmpeg:
        print("no --ffmpeg given; use --png-dir to dump frames", file=sys.stderr)
        return 2

    ffmpeg = Path(args.ffmpeg)
    if not ffmpeg.exists():
        print(f"ffmpeg not found at {ffmpeg}", file=sys.stderr)
        return 2

    def stream():
        for i in range(TOTAL):
            if i % 30 == 0:
                print(f"  frame {i}/{TOTAL}")
            yield render_frame(scene, i)

    print("rendering and encoding...")
    out = Path(args.out)
    encode(ffmpeg, stream(), None, audio, out)
    print("video saved", out, out.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
