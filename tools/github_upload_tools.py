"""把 tools/ 下的 Python 脚本上传到 GitHub 仓库 Tiwnkx/SereneCraft。

token 从环境变量 GH_TOKEN 读取，不写进脚本。
用法：
    $env:GH_TOKEN='...'; python tools/github_upload_tools.py
    $env:GH_TOKEN='...'; python tools/github_upload_tools.py make_pixel_icon.py make_pixel_gallery.py

说明：
- 默认上传 tools/ 下全部 *.py（不含 _get_ffmpeg.py 之外的临时文件）。
- 已存在的文件会先读取 sha 再 PUT 覆盖；不存在则新建。
- 走 api.github.com，不依赖 github.com 主域。
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "Tiwnkx"
REPO = "SereneCraft"
BRANCH = "main"
API = "https://api.github.com"
ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
SKIP = {"__init__.py"}


def token() -> str:
    t = os.environ.get("GH_TOKEN", "").strip()
    if not t:
        raise SystemExit("缺少环境变量 GH_TOKEN")
    return t


def api(method: str, path: str, data: dict | None = None):
    headers = {
        "Authorization": f"Bearer {token()}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "serenecraft-upload",
    }
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, raw


def get_sha(rel_path: str) -> str | None:
    status, data = api("GET", f"/repos/{OWNER}/{REPO}/contents/{rel_path}?ref={BRANCH}")
    if status == 200 and isinstance(data, dict):
        return data.get("sha")
    if status == 404:
        return None
    raise SystemExit(f"读取 {rel_path} 失败: {status} {data}")


def upload_one(path: Path, rel_path: str) -> bool:
    content = base64.b64encode(path.read_bytes()).decode("ascii")
    payload = {
        "message": f"Add {rel_path}",
        "content": content,
        "branch": BRANCH,
    }
    sha = get_sha(rel_path)
    if sha:
        payload["message"] = f"Update {rel_path}"
        payload["sha"] = sha
    status, data = api("PUT", f"/repos/{OWNER}/{REPO}/contents/{rel_path}", payload)
    if status in (200, 201):
        print(f"OK  {rel_path}  ({path.stat().st_size} 字节)")
        return True
    print(f"ERR {rel_path}: {status} {data}")
    return False


def main() -> int:
    args = sys.argv[1:]
    if args:
        files = [TOOLS / a for a in args]
    else:
        files = sorted(p for p in TOOLS.glob("*.py") if p.name not in SKIP)

    missing = [p for p in files if not p.exists()]
    if missing:
        print("文件不存在: " + ", ".join(str(p) for p in missing))
        return 2

    ok = 0
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if upload_one(p, rel):
            ok += 1
    print(f"\n完成 {ok}/{len(files)} 个文件")
    return 0 if ok == len(files) else 1


if __name__ == "__main__":
    raise SystemExit(main())
