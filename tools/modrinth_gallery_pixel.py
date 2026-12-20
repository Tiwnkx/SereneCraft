#!/usr/bin/env python3
"""用像素风画廊图替换 Modrinth 项目 ndfbaVhP 的两张旧图。"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.modrinth.com/v2"
ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / "promo" / "modrinth"
PROJECT = "ndfbaVhP"

IMAGES = [
    {
        "file": "gallery-cover.png",
        "title": "生活游乐场",
        "description": "SereneCraft 1.0.0 像素风宣传封面：运动、厨房、农耕、探索。",
        "ordering": "1",
    },
    {
        "file": "gallery-items-1.0.png",
        "title": "Items & blocks",
        "description": "SereneCraft 1.0.0 物品与方块展示：运动装备、厨房、作物与遗迹。",
        "ordering": "2",
    },
]


def token() -> str:
    tok = os.environ.get("MODRINTH_TOKEN", "").strip()
    if tok:
        return tok
    tmp = Path(os.environ.get("TEMP", "")) / "mrtok.txt"
    if tmp.exists():
        return tmp.read_text(encoding="utf-8").strip()
    return ""


def request(method: str, path: str, tok: str, body: bytes | None = None,
            content_type: str | None = None):
    headers = {
        "Authorization": tok,
        "User-Agent": "Tiwnkx/SereneCraft/1.0.0 (gallery)",
        "Accept": "application/json",
    }
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8", "replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def main() -> int:
    tok = token()
    if not tok:
        print("MODRINTH_TOKEN missing", file=sys.stderr)
        return 2

    status, project = request("GET", f"/project/{PROJECT}", tok)
    if status != 200:
        print(f"project fetch failed {status} {project}", file=sys.stderr)
        return 1

    # 删除现有两张旧图
    for item in project.get("gallery", []):
        for key in ("raw_url", "url"):
            target = item.get(key)
            if not target:
                continue
            quoted = urllib.parse.quote(target, safe="")
            st, resp = request("DELETE", f"/project/{PROJECT}/gallery?url={quoted}", tok)
            print(f"delete old gallery via {key}: {st}")
            if st in (200, 204):
                break

    # 上传新图
    for meta in IMAGES:
        path = GALLERY / meta["file"]
        if not path.exists():
            print(f"missing {path}", file=sys.stderr)
            return 2
        query = urllib.parse.urlencode({
            "ext": "png",
            "featured": "false",
            "title": meta["title"],
            "description": meta["description"],
            "ordering": meta["ordering"],
        })
        st, created = request(
            "POST", f"/project/{PROJECT}/gallery?{query}", tok,
            path.read_bytes(), "image/png",
        )
        print(f"add {meta['file']}: {st} {str(created)[:200]}")
        if st not in (200, 204):
            return 1

    status, project = request("GET", f"/project/{PROJECT}", tok)
    print("gallery now:", len(project.get("gallery", [])))
    for g in project.get("gallery", []):
        print(" -", g.get("title"), g.get("url"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
