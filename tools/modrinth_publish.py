"""Create the SereneCraft Modrinth project and upload version 1.0.0.

Requires:
  MODRINTH_TOKEN  a Modrinth personal access token with PROJECT_CREATE and VERSION_CREATE

The project is created as a draft. The version is uploaded as a release. If the
project is already draft, publishing it still requires the Modrinth review flow.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.modrinth.com/v2"
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "promo" / "modrinth"
JAR = PACKAGE / "serenecraft-1.0.0.jar"
ICON = PACKAGE / "icon.png"
DESCRIPTION = PACKAGE / "project-description.md"
CHANGELOG = PACKAGE / "changelog-1.0.0.md"

SUMMARY = (
    "A cozy Forge 1.20.1 expansion with badminton and basketball, a working "
    "kitchen and three crops, plus ancient ruins to explore."
)
SLUG = "serene-craft"
TITLE = "SereneCraft"
LICENSE_ID = "MIT"
SOURCE = "https://github.com/Tiwnkx/SereneCraft"
ISSUES = "https://github.com/Tiwnkx/SereneCraft/issues"


def multipart(fields: dict[str, str], files: dict[str, tuple[str, bytes, str]]) -> tuple[bytes, str]:
    boundary = "----SereneCraftBoundary7MA4YWxkTrZu0gW"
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
            content_type: str | None = None) -> tuple[int, dict | list | str]:
    headers = {
        "Authorization": token,
        "User-Agent": "Tiwnkx/SereneCraft/1.0.0 (Modrinth publish)",
        "Accept": "application/json",
    }
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8", "replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = raw
        return exc.code, detail


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("MODRINTH_TOKEN is not set.", file=sys.stderr)
        return 2
    for path in (JAR, ICON, DESCRIPTION, CHANGELOG):
        if not path.exists():
            print(f"Missing {path}", file=sys.stderr)
            return 2

    body = DESCRIPTION.read_text(encoding="utf-8")
    changelog = CHANGELOG.read_text(encoding="utf-8")
    project_data = {
        "slug": SLUG,
        "title": TITLE,
        "description": SUMMARY,
        "body": body,
        "categories": ["adventure", "food", "worldgen"],
        "additional_categories": [],
        "client_side": "required",
        "server_side": "required",
        "issues_url": ISSUES,
        "source_url": SOURCE,
        "wiki_url": None,
        "discord_url": None,
        "donation_urls": [],
        "license_id": LICENSE_ID,
        "project_type": "mod",
        "is_draft": True,
        "initial_versions": [],
        "gallery_items": [],
    }

    if args.dry_run:
        print(json.dumps(project_data, ensure_ascii=False, indent=2)[:2000])
        print("dry run: no request sent")
        return 0

    status, user = request("GET", "/user", token)
    if status != 200 or not isinstance(user, dict):
        print(f"Token check failed: {status} {user}", file=sys.stderr)
        return 1
    print(f"Token user: {user.get('username')} ({user.get('id')})")

    status, existing = request("GET", f"/project/{SLUG}", token)
    if status == 200 and isinstance(existing, dict):
        project_id = existing.get("id")
        print(f"Project already exists: {existing.get('slug')} {project_id} status={existing.get('status')}")
    elif status == 404:
        fields = {"data": json.dumps(project_data, ensure_ascii=False)}
        icon_bytes = ICON.read_bytes()
        payload, ctype = multipart(fields, {"icon": ("icon.png", icon_bytes, "image/png")})
        status, created = request("POST", "/project", token, payload, ctype)
        if status != 200 or not isinstance(created, dict):
            print(f"Create project failed: {status} {created}", file=sys.stderr)
            return 1
        project_id = created["id"]
        print(f"Created draft project: {created.get('slug')} {project_id} status={created.get('status')}")
    else:
        print(f"Slug lookup failed: {status} {existing}", file=sys.stderr)
        return 1

    patch_data = {
        "title": TITLE,
        "description": SUMMARY,
        "body": body,
        "categories": ["adventure", "food", "worldgen"],
        "additional_categories": ["equipment"],
        "client_side": "required",
        "server_side": "required",
        "issues_url": ISSUES,
        "source_url": SOURCE,
        "wiki_url": None,
        "discord_url": None,
        "donation_urls": [],
        "license_id": LICENSE_ID,
    }
    patch_payload = json.dumps(patch_data, ensure_ascii=False).encode("utf-8")
    status, patched = request("PATCH", f"/project/{project_id}", token, patch_payload, "application/json")
    if status not in (200, 204):
        print(f"Patch project failed: {status} {patched}", file=sys.stderr)
        return 1
    print(f"Updated project metadata: status={status}")

    status, icon_resp = request(
        "PATCH", f"/project/{project_id}/icon?ext=png", token, ICON.read_bytes(), "image/png",
    )
    print(f"Uploaded icon: {status}")

    old_versions: list[dict] = []
    status, versions = request("GET", f"/project/{project_id}/version", token)
    if status == 200 and isinstance(versions, list):
        old_versions = [v for v in versions if v.get("version_number") != "1.0.0"]

    version_data = {
        "name": "SereneCraft 1.0.0",
        "version_number": "1.0.0",
        "changelog": changelog,
        "dependencies": [],
        "game_versions": ["1.20.1"],
        "version_type": "release",
        "loaders": ["forge"],
        "featured": False,
        "status": "listed",
        "project_id": project_id,
        "file_parts": ["file"],
        "primary_file": "file",
        "environment": "client_and_server",
    }
    fields = {"data": json.dumps(version_data, ensure_ascii=False)}
    payload, ctype = multipart(fields, {"file": (JAR.name, JAR.read_bytes(), "application/java-archive")})
    status, version = request("POST", "/version", token, payload, ctype)
    if status != 200 or not isinstance(version, dict):
        print(f"Create version failed: {status} {version}", file=sys.stderr)
        return 1
    print(f"Uploaded version: {version.get('version_number')} {version.get('id')} status={version.get('status')}")
    for old in old_versions:
        if old.get("status") == "archived":
            continue
        status, archived = request(
            "PATCH", f"/version/{old['id']}", token,
            json.dumps({"status": "archived"}).encode("utf-8"), "application/json",
        )
        print(f"Archive old version {old.get('version_number')}: {status} {archived}")
    print(f"Project page: https://modrinth.com/mod/{SLUG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
