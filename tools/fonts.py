"""跨平台字体解析：Windows / macOS / Linux 逐级回退，找不到时退回 PIL 默认字体。

用法：
    import fonts
    f = fonts.truetype(fonts.FONT_BD, 48)      # 逻辑名
    f = fonts.truetype("msyhbd.ttc", 48)       # 具体文件名也可以

可通过环境变量 SERENECRAFT_FONT_DIR 指定额外的字体目录（优先查找）。
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import ImageFont

FONT_DIRS: list[Path] = []
_env = os.environ.get("SERENECRAFT_FONT_DIR")
if _env:
    FONT_DIRS.append(Path(_env))

if os.name == "nt":
    FONT_DIRS.append(Path(r"C:\Windows\Fonts"))
else:
    FONT_DIRS += [
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        Path.home() / ".fonts",
        Path.home() / ".local" / "share" / "fonts",
    ]
    if os.uname().sysname == "Darwin":
        FONT_DIRS += [
            Path("/System/Library/Fonts"),
            Path("/Library/Fonts"),
            Path.home() / "Library" / "Fonts",
        ]

# 逻辑名 -> 候选文件名（按优先级）
_CANDIDATES: dict[str, list[str]] = {
    "cjk_bold": [
        "msyhbd.ttc", "msyh.ttc", "PingFang.ttc", "STHeiti Medium.ttc",
        "NotoSansCJK-Bold.ttc", "NotoSansCJK-Regular.ttc", "wqy-zenhei.ttc",
        "DejaVuSans-Bold.ttf",
    ],
    "cjk_regular": [
        "msyh.ttc", "msyhbd.ttc", "PingFang.ttc", "STHeiti Light.ttc",
        "NotoSansCJK-Regular.ttc", "wqy-zenhei.ttc", "DejaVuSans.ttf",
    ],
    "mono": [
        "consola.ttf", "consolab.ttf", "Menlo.ttc",
        "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf",
    ],
    "en_bold": [
        "segoeuib.ttf", "segoeui.ttf", "Helvetica.ttc",
        "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf",
    ],
    "en_regular": [
        "segoeui.ttf", "Helvetica.ttc", "DejaVuSans.ttf",
        "LiberationSans-Regular.ttf", "arial.ttf",
    ],
}

FONT_BD = "cjk_bold"
FONT_RG = "cjk_regular"
FONT_MONO = "mono"
FONT_EN = "en_bold"
FONT_EN_RG = "en_regular"

_index: dict[str, Path] | None = None


def _get_index() -> dict[str, Path]:
    global _index
    if _index is None:
        idx: dict[str, Path] = {}
        for d in FONT_DIRS:
            if not d.is_dir():
                continue
            for p in d.rglob("*"):
                if p.is_file() and p.suffix.lower() in (".ttf", ".ttc", ".otf"):
                    idx.setdefault(p.name.lower(), p)
        _index = idx
    return _index


def resolve(key: str) -> str | None:
    """把逻辑名或文件名解析为存在的字体路径；找不到返回 None。"""
    names = _CANDIDATES.get(key) or [key]
    for n in names:
        for d in FONT_DIRS:
            p = d / n
            if p.is_file():
                return str(p)
    idx = _get_index()
    for n in names:
        p = idx.get(n.lower())
        if p is not None:
            return str(p)
    return None


def truetype(key: str, size: int):
    """加载字体，失败时逐级回退，最终返回 PIL 默认字体。"""
    path = resolve(key)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    for n in _CANDIDATES.get(key, []):
        for d in FONT_DIRS:
            p = d / n
            if p.is_file():
                try:
                    return ImageFont.truetype(str(p), size)
                except OSError:
                    continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()
