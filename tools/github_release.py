"""创建 SereneCraft 1.0.0 的 GitHub Release 并上传资产。

token 从环境变量 GH_TOKEN 读取，不写进脚本。
用法：
    $env:GH_TOKEN='...'; python tools/github_release.py
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OWNER = "Tiwnkx"
REPO = "SereneCraft"
API = "https://api.github.com"
UPLOAD = "https://uploads.github.com"
TAG = "v1.0.0"
NAME = "SereneCraft 1.0.0"

BASE = Path(r"D:\Documents\deepseek-harness\default-workspace\serenecraft")
MARKDOWN = BASE / "promo" / "modrinth" / "github-release-1.0.0.md"
ASSETS = [
    (BASE / "promo" / "modrinth" / "serenecraft-1.0.0.jar", "application/java-archive"),
    (BASE / "serenecraft-1.0.0-source.zip", "application/zip"),
]


def token() -> str:
    t = os.environ.get("GH_TOKEN", "").strip()
    if not t:
        raise SystemExit("缺少环境变量 GH_TOKEN")
    return t


def api(method: str, url: str, data: bytes | None = None,
        ctype: str = "application/json"):
    headers = {
        "Authorization": f"Bearer {token()}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "serenecraft-release",
    }
    if data is not None:
        headers["Content-Type"] = ctype
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=180) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def main() -> None:
    body = MARKDOWN.read_text(encoding="utf-8")
    print(f"release body: {len(body)} 字符")

    status, me = api("GET", f"{API}/user")
    if status != 200:
        raise SystemExit(f"token 无效: {status} {me}")
    print(f"身份: {me['login']}")

    # 已有就复用
    status, rel = api("GET", f"{API}/repos/{OWNER}/{REPO}/releases/tags/{TAG}")
    if status == 200:
        print(f"复用已有 release id={rel['id']}")
    elif status == 404:
        payload = {
            "tag_name": TAG,
            "target_commitish": "main",
            "name": NAME,
            "body": body,
            "draft": False,
            "prerelease": False,
        }
        status, rel = api("POST", f"{API}/repos/{OWNER}/{REPO}/releases",
                          json.dumps(payload).encode("utf-8"))
        if status not in (200, 201):
            raise SystemExit(f"创建 release 失败: {status} {rel}")
        print(f"已创建 release id={rel['id']}  {rel['html_url']}")
    else:
        raise SystemExit(f"查询 release 失败: {status} {rel}")

    existing = {a["name"]: a["id"] for a in rel.get("assets", [])}

    for path, ctype in ASSETS:
        if not path.exists():
            print(f"跳过（不存在）: {path.name}")
            continue
        if path.name in existing:
            print(f"已存在，先删除旧资产: {path.name} (id={existing[path.name]})")
            api("DELETE", f"{API}/repos/{OWNER}/{REPO}/releases/assets/{existing[path.name]}")
        data = path.read_bytes()
        url = (f"{UPLOAD}/repos/{OWNER}/{REPO}/releases/{rel['id']}/assets"
               f"?name={urllib.parse.quote(path.name)}")
        status, res = api("POST", url, data, ctype=ctype)
        if status in (200, 201):
            print(f"上传成功: {path.name}  {res['size']:,} 字节")
        else:
            print(f"上传失败: {path.name} -> {status} {res}")

    status, final = api("GET", f"{API}/repos/{OWNER}/{REPO}/releases/tags/{TAG}")
    if status == 200:
        print("\n=== 最终状态 ===")
        print(f"页面   : {final['html_url']}")
        print(f"标签   : {final['tag_name']}   标题: {final['name']}")
        print(f"草稿   : {final['draft']}   预发布: {final['prerelease']}")
        for a in final["assets"]:
            print(f"  资产: {a['name']:32} {a['size']:>10,} 字节  {a['browser_download_url']}")


if __name__ == "__main__":
    main()
