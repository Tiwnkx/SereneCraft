"""Assemble the SereneCraft 1.0.1 promo from raw gameplay clips.

Pipeline
--------
1. probe every clip in promo/raw/ and centre-crop it to the requested length
2. normalise everything to 1920x1080 / 30 fps / no audio
3. render the intertitle cards with Pillow, in the same palette as the intro
4. concat the segments in timeline order
5. optionally lay a BGM track underneath

Usage
-----
    python tools/make_promo_video.py                    # build from promo/raw
    python tools/make_promo_video.py --list             # show the plan only
    python tools/make_promo_video.py --bgm promo/bgm.mp3
    python tools/make_promo_video.py --keep             # keep intermediate files

Clips that are missing from promo/raw/ are skipped with a warning, so the
video still builds while you are still recording.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "promo" / "raw"
BUILD = ROOT / "promo" / "_build"
OUT = ROOT / "promo" / "serenecraft_v101_promo.mp4"
LOGO = ROOT / "src" / "main" / "resources" / "serenecraft.png"

FFMPEG = ROOT / "tools" / "_ffmpeg" / "package" / "ffmpeg.exe"
FFPROBE = ROOT / "tools" / "_ffmpeg" / "package" / "ffprobe.exe"
PROBE_MODE = "ffprobe"  # downgraded to "ffmpeg" when ffprobe.exe is absent

W, H, FPS = 1920, 1080, 30

FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

BG = (14, 26, 30)
CREAM = (246, 236, 207)
ORANGE = (255, 198, 80)
ACCENT = (232, 99, 54)
TEAL = (42, 150, 146)

# ---------------------------------------------------------------- plan

# card id -> (big line, small line, accent colour)
CARDS = {
    "intro": ("悠然工艺", "S E R E N E C R A F T   ·   1 . 0 . 1", ACCENT),
    "sports": ("运动", "SPORTS  ·  羽毛球 / 篮球 / 排球", ACCENT),
    "kitchen": ("厨房与农耕", "KITCHEN  &  FARMING  ·  石灶 / 砧板 / 五种作物", ACCENT),
    "explore": ("探索与遗迹", "EXPLORATION  ·  神龛 / 营地 / 远古冠军", ACCENT),
    "outro": ("SereneCraft 1.0.1", "Forge 1.20.1  ·  MIT  ·  免费下载", ACCENT),
}

# ("card", id, seconds) or ("clip", filename, seconds)
TIMELINE: list[tuple[str, str, float]] = [
    ("card", "intro", 3.0),
    ("card", "sports", 2.5),
    ("clip", "02_badminton.mp4", 8.0),
    ("clip", "03_basketball.mp4", 8.0),
    ("clip", "04_volleyball.mp4", 7.0),
    ("clip", "05_beach_court.mp4", 4.0),
    ("card", "kitchen", 2.5),
    ("clip", "06_stove.mp4", 9.0),
    ("clip", "07_cutting_board.mp4", 7.0),
    ("clip", "08_crops.mp4", 6.0),
    ("card", "explore", 2.5),
    ("clip", "09_shrine.mp4", 5.0),
    ("clip", "10_camp.mp4", 4.0),
    ("clip", "11_boss_summon.mp4", 5.0),
    ("clip", "12_boss_fight.mp4", 8.0),
    ("clip", "13_trophy.mp4", 5.0),
    ("card", "outro", 4.0),
]


# ---------------------------------------------------------------- helpers


def run(cmd: list[str], quiet: bool = True) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        tail = (res.stderr or "").strip().splitlines()[-12:]
        raise SystemExit("ffmpeg failed:\n  " + "\n  ".join(tail))


def probe_duration(path: Path) -> float:
    """Read the clip length from ffmpeg's own banner.

    The bundled npm package ships ffmpeg.exe without ffprobe.exe, so we parse the
    `Duration: HH:MM:SS.ss` line that ffmpeg prints to stderr when given only -i.
    """
    if PROBE_MODE == "ffprobe":
        res = subprocess.run(
            [str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if res.returncode == 0:
            try:
                return float(json.loads(res.stdout)["format"]["duration"])
            except (KeyError, ValueError):
                return 0.0
        return 0.0

    res = subprocess.run(
        [str(FFMPEG), "-hide_banner", "-i", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    match = re.search(r"Duration:\s*(\d+):(\d\d):(\d\d(?:\.\d+)?)", res.stderr or "")
    if not match:
        return 0.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


NORMALISE = (
    f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
    f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,"
    f"fps={FPS},setsar=1,format=yuv420p"
)


# ---------------------------------------------------------------- cards


def find_font(preferred: str, size: int) -> ImageFont.FreeTypeFont:
    for path in (preferred, FONT_BD, FONT_RG):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_card(card_id: str) -> Image.Image:
    big, small, accent = CARDS[card_id]
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # soft radial glow in the lower right, echoing the intro palette
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for radius, alpha in ((680, 18), (460, 28), (240, 40)):
        gd.ellipse((1380 - radius, 760 - radius, 1380 + radius, 760 + radius),
                   fill=(255, 190, 110, alpha))
    im = Image.alpha_composite(im.convert("RGBA"),
                               glow.filter(ImageFilter.GaussianBlur(90))).convert("RGB")
    d = ImageDraw.Draw(im)

    # faint grid, gives the flat background some texture
    for x in range(0, W, 96):
        d.line((x, 0, x, H), fill=(22, 38, 42), width=1)
    for y in range(0, H, 96):
        d.line((0, y, W, y), fill=(22, 38, 42), width=1)

    f_big = find_font(FONT_BD, 132)
    f_small = find_font(FONT_MONO, 30)

    probe = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    bw = probe.textlength(big, font=f_big)
    x = (W - bw) / 2

    d.text((x + 5, 460 + 6), big, font=f_big, fill=(0, 0, 0))
    d.text((x, 460), big, font=f_big, fill=CREAM)

    # accent bar under the title
    d.rounded_rectangle((x, 630, x + min(bw, 520), 646), radius=8, fill=accent)

    sw = probe.textlength(small, font=f_small)
    d.text(((W - sw) / 2, 686), small, font=f_small, fill=ORANGE)

    # logo bottom right
    try:
        logo = Image.open(LOGO).convert("RGBA").resize((72, 72), Image.LANCZOS)
        im.paste(logo, (W - 118, H - 118), logo)
    except OSError:
        pass

    return im


def card_segment(card_id: str, seconds: float) -> Path:
    png = BUILD / f"card_{card_id}.png"
    if not png.exists():
        render_card(card_id).save(png)
    out = BUILD / f"seg_card_{card_id}.mp4"
    frames = max(1, int(round(seconds * FPS)))
    # slow 4% push-in, plus fade in and out, so the card is not dead flat
    vf = (
        f"scale={int(W * 1.04)}:{int(H * 1.04)},"
        f"zoompan=z='min(1.04,1+0.0006*on)':d={frames}:s={W}x{H}:fps={FPS},"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, seconds - 0.35):.2f}:d=0.35,"
        f"setsar=1,format=yuv420p"
    )
    run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
         "-loop", "1", "-i", str(png), "-t", f"{seconds:.3f}",
         "-vf", vf, "-r", str(FPS), "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(out)])
    return out


def clip_segment(name: str, seconds: float) -> Path | None:
    src = RAW / name
    if not src.exists():
        return None
    have = probe_duration(src)
    if have <= 0.2:
        print(f"  ! {name}: unreadable, skipped")
        return None

    # centre-crop: drop equal amounts from both ends
    if have > seconds + 0.2:
        start = (have - seconds) / 2
        take = seconds
    else:
        start = 0.0
        take = have
        print(f"  ! {name}: only {have:.1f}s, wanted {seconds:.1f}s (using all of it)")

    out = BUILD / f"seg_{Path(name).stem}.mp4"
    run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
         "-ss", f"{start:.3f}", "-i", str(src), "-t", f"{take:.3f}",
         "-vf", NORMALISE, "-r", str(FPS), "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(out)])
    return out


# ---------------------------------------------------------------- build


def main() -> int:
    global FFMPEG, PROBE_MODE

    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="print the plan and exit")
    ap.add_argument("--bgm", default="", help="background music file")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--keep", action="store_true", help="keep intermediate files")
    ap.add_argument("--ffmpeg", default=str(FFMPEG), help="path to ffmpeg.exe")
    args = ap.parse_args()

    FFMPEG = Path(args.ffmpeg)
    PROBE_MODE = "ffprobe" if FFPROBE.exists() else "ffmpeg"

    total_planned = sum(sec for _, _, sec in TIMELINE)
    if args.list:
        print(f"plan: {len(TIMELINE)} segments, {total_planned:.1f}s total\n")
        for kind, ref, sec in TIMELINE:
            if kind == "card":
                mark = "card"
                note = CARDS[ref][0]
            else:
                exists = "ok" if (RAW / ref).exists() else "MISSING"
                mark = f"clip[{exists}]"
                note = ref
            print(f"  {sec:>5.1f}s  {mark:<13} {note}")
        return 0

    if not Path(FFMPEG).exists():
        print(f"missing {FFMPEG}", file=sys.stderr)
        print("pass --ffmpeg <path> or unpack the bundle into tools/_ffmpeg", file=sys.stderr)
        return 2
    if not Path(FFPROBE).exists():
        print("note: ffprobe.exe not found, falling back to ffmpeg for duration probing")

    BUILD.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)

    if not any(RAW.iterdir()):
        print(f"no clips in {RAW}", file=sys.stderr)
        print("see promo/shoot-list.md for what to record", file=sys.stderr)
        return 2

    print(f"assembling {len(TIMELINE)} segments")
    segments: list[Path] = []
    for kind, ref, sec in TIMELINE:
        if kind == "card":
            print(f"  card {ref} ({sec}s)")
            segments.append(card_segment(ref, sec))
        else:
            seg = clip_segment(ref, sec)
            if seg is None:
                print(f"  clip {ref}: missing, skipped")
                continue
            print(f"  clip {ref} ({sec}s)")
            segments.append(seg)

    if not segments:
        print("nothing to assemble", file=sys.stderr)
        return 2

    listing = BUILD / "concat.txt"
    listing.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in segments) + "\n",
        encoding="utf-8",
    )

    joined = BUILD / "joined.mp4"
    run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
         "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", str(joined)])

    out = Path(args.out)
    if args.bgm:
        bgm = Path(args.bgm)
        if not bgm.exists():
            print(f"BGM not found: {bgm}", file=sys.stderr)
            return 2
        video_len = probe_duration(joined)
        if video_len <= 0.5:
            print("could not read the joined length, refusing to mix audio", file=sys.stderr)
            return 2
        fade_out_start = max(0.0, video_len - 1.6)
        # loop the track if it is shorter than the video; fade in quickly, fade out at the end
        af = (
            "volume=0.72,"
            f"afade=t=in:st=0:d=0.9,"
            f"afade=t=out:st={fade_out_start:.2f}:d=1.6"
        )
        print(f"mixing BGM ({video_len:.1f}s video, looped if needed)")
        run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(joined), "-stream_loop", "-1", "-i", str(bgm),
             "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-af", af, "-t", f"{video_len:.3f}",
             "-movflags", "+faststart", str(out)])
    else:
        run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(joined), "-c", "copy", "-movflags", "+faststart", str(out)])

    size = out.stat().st_size
    dur = probe_duration(out)
    print()
    print(f"video: {out}")
    print(f"  {dur:.1f}s  {size / 1024 / 1024:.2f} MB")
    if not args.bgm:
        print("  no audio track - pass --bgm <file> to add music")

    if not args.keep:
        for p in BUILD.iterdir():
            if p.is_file():
                p.unlink()
        shutil.rmtree(BUILD, ignore_errors=True)
        print("  intermediate files removed (pass --keep to keep them)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())