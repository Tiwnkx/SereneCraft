"""Synthesise an original, copyright-free BGM track for the promo video.

Nothing here is sampled from anything: every note is generated from sine partials
and noise, so the resulting file is yours to publish.

Style: warm, light, a little bouncy -- major key, plucked melody over a soft pad,
a simple kick/hat for pulse. 92 s by default, which matches the promo timeline.

Usage
-----
    python tools/make_promo_bgm.py
    python tools/make_promo_bgm.py --duration 92 --out promo/bgm/promo.wav
"""

from __future__ import annotations

import argparse
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "promo" / "bgm" / "serenecraft_promo_bgm.wav"

SR = 48_000
BPM = 120
BEAT = 60.0 / BPM          # 0.5 s
BAR = BEAT * 4             # 2.0 s

# C major, one octave above middle C for the melody, low for the bass
NOTE = {
    "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61,
    "G3": 196.00, "A3": 220.00, "B3": 246.94,
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
    "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99, "A5": 880.00,
}

# four-bar progression, repeated; (bass note, pad triad)
PROGRESSION = [
    ("C3", ("C4", "E4", "G4")),   # I
    ("A3", ("A3", "C4", "E4")),   # vi
    ("F3", ("F3", "A3", "C4")),   # IV
    ("G3", ("G3", "B3", "D4")),   # V
]

# one melodic phrase per bar of the progression (beat, note, length in beats)
PHRASES = [
    [(0, "E5", 1), (1, "D5", 1), (2, "C5", 1), (3, "D5", 1)],
    [(0, "A4", 1), (1, "C5", 1), (2, "E5", 1.5), (3.5, "C5", 0.5)],
    [(0, "F4", 1), (1, "A4", 1), (2, "C5", 1), (3, "A4", 1)],
    [(0, "G4", 1), (1, "B4", 1), (2, "D5", 1.5), (3.5, "G4", 0.5)],
]

# variation used in the second half, an octave-flipped answer
PHRASES_B = [
    [(0, "G5", 1), (1, "E5", 1), (2, "D5", 1), (3, "E5", 1)],
    [(0, "C5", 1), (1, "E5", 1), (2, "A5", 1.5), (3.5, "E5", 0.5)],
    [(0, "A4", 1), (1, "C5", 1), (2, "F4", 1), (3, "A4", 1)],
    [(0, "B4", 1), (1, "D5", 1), (2, "G4", 1.5), (3.5, "B4", 0.5)],
]


def env_pluck(n: int, attack: float = 0.006, decay: float = 5.5) -> np.ndarray:
    t = np.arange(n) / SR
    return (1.0 - np.exp(-t / attack)) * np.exp(-t * decay)


def env_pad(n: int, attack: float = 0.45, release: float = 0.35) -> np.ndarray:
    t = np.arange(n) / SR
    total = n / SR
    a = np.clip(t / attack, 0.0, 1.0)
    r = np.clip((total - t) / release, 0.0, 1.0)
    return a * r


def pluck(freq: float, dur: float, amp: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = (
        1.00 * np.sin(2 * np.pi * freq * t)
        + 0.42 * np.sin(2 * np.pi * freq * 2 * t)
        + 0.18 * np.sin(2 * np.pi * freq * 3 * t)
        + 0.07 * np.sin(2 * np.pi * freq * 4 * t)
    )
    return sig * env_pluck(n) * amp


def pad_note(freq: float, dur: float, amp: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    # slight detune pair for width, plus a soft fifth
    sig = (
        0.55 * np.sin(2 * np.pi * freq * t)
        + 0.35 * np.sin(2 * np.pi * freq * 1.003 * t)
        + 0.18 * np.sin(2 * np.pi * freq * 1.5 * t)
    )
    return sig * env_pad(n) * amp


def bass_note(freq: float, dur: float, amp: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    return sig * env_pluck(n, attack=0.01, decay=2.2) * amp


def kick(amp: float = 1.0) -> np.ndarray:
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    freq = 120.0 * np.exp(-t * 26) + 48.0          # pitch drop
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-t * 11) * amp


def hat(amp: float = 1.0, seed: int = 0) -> np.ndarray:
    n = int(0.06 * SR)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    # cheap high-pass: difference of consecutive samples
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-np.arange(n) / SR * 70) * amp


def mix(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0) -> None:
    start = int(at * SR)
    end = min(len(buf), start + len(sig))
    if start >= len(buf):
        return
    buf[start:end] += sig[: end - start] * gain


def build(duration: float) -> np.ndarray:
    total = int(duration * SR) + SR          # a little tail
    left = np.zeros(total, dtype=np.float64)
    right = np.zeros(total, dtype=np.float64)

    n_bars = int(np.ceil(duration / BAR))
    rng = np.random.default_rng(7)

    for bar in range(n_bars):
        t0 = bar * BAR
        if t0 >= duration:
            break

        bass_name, triad = PROGRESSION[bar % 4]
        # second half is a little fuller
        second_half = bar >= n_bars // 2

        # --- pad: whole bar
        pad_gain = 0.16 if not second_half else 0.19
        for note in triad:
            sig = pad_note(NOTE[note], BAR * 1.05, amp=pad_gain)
            mix(left, sig, t0, 1.0)
            mix(right, sig, t0 + 0.012, 1.0)   # tiny offset = width

        # --- bass: beats 1 and 3
        for beat in (0, 2):
            sig = bass_note(NOTE[bass_name] / 2, BEAT * 1.4, amp=0.30)
            mix(left, sig, t0 + beat * BEAT)
            mix(right, sig, t0 + beat * BEAT)

        # --- melody
        phrase = (PHRASES_B if second_half else PHRASES)[bar % 4]
        for beat, note, length in phrase:
            # drop a note now and then so it does not feel mechanical
            if rng.random() < 0.08:
                continue
            amp = 0.20 if not second_half else 0.23
            sig = pluck(NOTE[note], length * BEAT * 1.9, amp=amp)
            pan = 0.5 + 0.18 * np.sin(bar * 0.7)
            mix(left, sig, t0 + beat * BEAT, 1.0 - pan * 0.4)
            mix(right, sig, t0 + beat * BEAT, pan * 1.0)

        # --- percussion: kick on 1 and 3, hats on eighths
        for beat in (0, 2):
            sig = kick(amp=0.34 if second_half else 0.26)
            mix(left, sig, t0 + beat * BEAT)
            mix(right, sig, t0 + beat * BEAT)
        for eighth in range(8):
            if eighth % 2 == 1 and not second_half:
                continue
            sig = hat(amp=0.055, seed=bar * 8 + eighth)
            at = t0 + eighth * BEAT / 2
            mix(left, sig, at, 1.0)
            mix(right, sig, at + 0.004, 1.0)

    stereo = np.stack([left, right], axis=1)
    stereo = stereo[: int(duration * SR)]

    # gentle low-pass to take the edge off the digital sines (3-tap moving average)
    kernel = np.array([0.25, 0.5, 0.25])
    for ch in range(2):
        stereo[:, ch] = np.convolve(stereo[:, ch], kernel, mode="same")

    # fade in / fade out
    fade_in = int(0.8 * SR)
    fade_out = int(2.2 * SR)
    stereo[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    stereo[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    # normalise to a comfortable level
    peak = np.max(np.abs(stereo))
    if peak > 0:
        stereo *= 0.72 / peak
    return stereo


def write_wav(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(data, -1.0, 1.0)
    pcm = (pcm * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(SR)
        fh.writeframes(pcm.tobytes())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=92.0)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    print(f"building {args.duration:.0f}s of music at {SR} Hz")
    data = build(args.duration)
    out = Path(args.out)
    write_wav(out, data)

    rms = float(np.sqrt(np.mean(data ** 2)))
    peak = float(np.max(np.abs(data)))
    db = lambda x: 20 * np.log10(max(x, 1e-9))
    print(f"wrote {out}")
    print(f"  {out.stat().st_size / 1024 / 1024:.2f} MB")
    print(f"  rms {db(rms):.1f} dB   peak {db(peak):.1f} dB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())