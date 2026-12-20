"""Deterministic repair for the README files mangled by a PowerShell round trip.

Background
----------
The original files were valid UTF-8. A `Set-Content` round trip replaced the
third byte of thirty 3-byte CJK/punctuation characters with 0x3F ('?'), which
shortened each file by exactly one byte per damaged character.

A first repair attempt replaced the '?' with the correct 3-byte sequence but
left the original two prefix bytes in place, producing a duplicated prefix such
as `E2 80 E2 80 94`.

Repair rule
-----------
In valid UTF-8 a lead byte (C2..F4) is never followed by another lead byte, and
a continuation byte is always preceded by a lead byte. So any lead byte that
directly follows a lead byte is a leftover and can be dropped. Repeating that
single rule until the buffer decodes cleanly repairs both damage patterns.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# byte counts per lead byte
LEAD_LEN = {}


def build_lead_table() -> None:
    for b in range(0xC2, 0xE0):
        LEAD_LEN[b] = 2
    for b in range(0xE0, 0xF0):
        LEAD_LEN[b] = 3
    for b in range(0xF0, 0xF5):
        LEAD_LEN[b] = 4


def is_lead(b: int) -> bool:
    return 0xC2 <= b <= 0xF4


def repair(data: bytes) -> tuple[bytes, int, int]:
    """Drop leftover lead bytes until the buffer is valid UTF-8."""
    buf = bytearray(data)
    dropped = 0
    rounds = 0
    while True:
        rounds += 1
        try:
            buf.decode("utf-8")
            break
        except UnicodeDecodeError as exc:
            pos = exc.start

        # case 1: a lead byte followed by another lead byte -> drop the first
        if pos + 1 < len(buf) and is_lead(buf[pos]) and is_lead(buf[pos + 1]):
            del buf[pos]
            dropped += 1
            continue

        # case 2: a lead byte whose continuation bytes are missing/short
        if is_lead(buf[pos]):
            need = LEAD_LEN.get(buf[pos], 0)
            have = 0
            for k in range(1, need):
                if pos + k < len(buf) and 0x80 <= buf[pos + k] <= 0xBF:
                    have += 1
                else:
                    break
            if have < need - 1:
                del buf[pos]
                dropped += 1
                continue

        # case 3: a stray continuation byte at a character boundary
        if 0x80 <= buf[pos] <= 0xBF:
            del buf[pos]
            dropped += 1
            continue

        raise SystemExit(f"cannot repair at {pos}: {exc.reason}")

        if rounds > 10000:
            raise SystemExit("repair did not converge")

    return bytes(buf), dropped, rounds


def main() -> int:
    build_lead_table()
    for name in ("README.md", "README.zh-CN.md", "gradle.properties"):
        path = ROOT / name
        raw = path.read_bytes()

        if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
            raw = raw.decode("utf-16").encode("utf-8")
            print(f"{name}: re-encoded from UTF-16")

        fixed, dropped, rounds = repair(raw)
        path.write_bytes(fixed)

        text = fixed.decode("utf-8")
        lines = text.splitlines()
        print(f"{name}: {dropped} leftover byte(s) dropped in {rounds} round(s), "
              f"{len(fixed)} bytes, {len(lines)} lines")
        for line in lines[:8]:
            print("    " + line)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
