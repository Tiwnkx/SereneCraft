"""Bump README.md to 1.0.1 and restore the spaces lost around dashes and arrows."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "README.md"
text = path.read_text(encoding="utf-8")
before = len(text)

text = text.replace(
    "**Version:** 1.1.0 \u2014Summer Sports Festival",
    "**Version:** 1.0.1",
)
text = text.replace(
    "## What's new in 1.1",
    "## What's new in 1.0.1",
)
text = text.replace(
    "(README.zh-CN.md)\u3002\n## Installation",
    "(README.zh-CN.md)\u3002\n\n## Installation",
)
# an em dash or arrow glued to the next word lost its trailing space
text = re.sub("\u2014(?=\\S)", "\u2014 ", text)
text = re.sub("\u2192(?=\\S)", "\u2192 ", text)

path.write_text(text, encoding="utf-8")
print(f"README.md: {before} -> {len(text)} chars")
print()
for probe in ("**Version:**", "What's new", "Beach Court**", "Potato ", "中文说明"):
    for line in text.splitlines():
        if probe in line:
            print("  " + line.strip()[:120])
            break
