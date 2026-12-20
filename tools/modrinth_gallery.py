"""Replace the Modrinth gallery 'items' image with the 1.0 item showcase."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.modrinth.com/v2"
ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "promo" / "modrinth" / "gallery-items-1.0.png"
PROJECT = "ndfbaVhP"


def multipart(fields: dict[str, str], files: dict[str, tuple[str, bytes, str]]) -> tuple[bytes, str]:
    boundary = "----SereneCraftGallery7MA4YWxkTrZu0gW"
    out = bytearray()
    for name, value in fields.items():
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
        out += value.encode("utf-8") + b"\r\n"
    for name, (filename, content, content_type) in files.items():
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode()
        out += f"Content-Type: {content_type}\r\n\r\n".encode()
        out += content + b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def request(method: str, path: str, token: str, body: bytes | None = None,
            content_type: str | None = None):
    headers = {
        "Authorization": token,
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
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("MODRINTH_TOKEN missing", file=sys.stderr)
        return 2
    if not IMAGE.exists():
        print(f"missing {IMAGE}", file=sys.stderr)
        return 2

    status, project = request("GET", f"/project/{PROJECT}", token)
    if status != 200:
        print(f"project fetch failed {status} {project}", file=sys.stderr)
        return 1

    # remove the old 1.1-era item showcase
    for item in project.get("gallery", []):
        title = (item.get("title") or "").strip().lower()
        if title == "items":
            for key in ("url", "raw_url"):
                target = item.get(key)
                if not target:
                    continue
                quoted = urllib.parse.quote(target, safe="")
                status, resp = request(
                    "DELETE", f"/project/{PROJECT}/gallery?url={quoted}", token
                )
                print(f"delete old gallery via {key}: {status} {resp}")
                if status in (200, 204):
                    break

    fields = {
        "featured": "false",
        "title": "Items & blocks",
        "description": "SereneCraft 1.0.0 items and blocks: sports gear, kitchen, crops, and relics.",
        "ordering": "2",
    }
    query = urllib.parse.urlencode(
        {
            "ext": "png",
            "featured": "false",
            "title": fields["title"],
            "description": fields["description"],
            "ordering": fields["ordering"],
        }
    )
    status, created = request(
        "POST", f"/project/{PROJECT}/gallery?{query}", token, IMAGE.read_bytes(), "image/png"
    )
    print(f"add gallery: {status} {json.dumps(created, ensure_ascii=False)[:300] if isinstance(created, dict) else created}")
    return 0 if status in (200, 204) else 1


if __name__ == "__main__":
    import urllib.parse

    raise SystemExit(main())
