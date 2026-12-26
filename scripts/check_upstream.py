#!/usr/bin/env python3
"""Update the Flatpak packaging files to the latest upstream hibiki release."""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "io.github.akkirrai1337.Hibiki.yml"
METAINFO = ROOT / "io.github.akkirrai1337.Hibiki.metainfo.xml"
README = ROOT / "README.md"
RELEASE_API = "https://api.github.com/repos/akkirrai1337/hibiki/releases/latest"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "hibiki-flatpak-updater",
            "Accept": "application/vnd.github+json",
        },
    )
    token = os.environ.get("GITHUB_TOKEN")
    # Only the API needs the token. Release assets redirect to another host, and the
    # token must not follow them there.
    if token and url.startswith("https://api.github.com/"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def version_key(version: str) -> tuple[int, int, int, str] | None:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+](.*))?", version)
    if not match:
        return None
    major, minor, patch, suffix = match.groups()
    return int(major), int(minor), int(patch), suffix or ""


def current_version(manifest: str) -> str | None:
    match = re.search(
        r"releases/download/v([^/]+)/hibiki-v[^/]+-linux-x64\.AppImage", manifest
    )
    if match:
        return match.group(1)
    match = re.search(r"\| Версия \| ([^ |]+) \|", manifest)
    return match.group(1) if match else None


def write_output(updated: bool, version: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as output:
        output.write(f"updated={str(updated).lower()}\n")
        output.write(f"version={version}\n")


def main() -> int:
    release = json.loads(fetch(RELEASE_API))
    assets = {asset["name"]: asset for asset in release.get("assets", [])}
    manifest_asset = assets.get("update-manifest.json")
    if not manifest_asset:
        raise SystemExit("latest release has no update-manifest.json")

    upstream = json.loads(fetch(manifest_asset["browser_download_url"]))
    latest = str(upstream["version"]).removeprefix("v")
    linux = upstream.get("platforms", {}).get("linux-x64")
    if not linux:
        raise SystemExit("latest release has no linux-x64 build")

    manifest_text = MANIFEST.read_text(encoding="utf-8")
    current = current_version(manifest_text)
    if not current:
        raise SystemExit("cannot find the current version in the manifest")

    latest_key = version_key(latest)
    current_key = version_key(current)
    if not latest_key or not current_key:
        raise SystemExit(f"unsupported version format: {current!r} or {latest!r}")

    if latest_key <= current_key:
        print(f"up to date: {current}")
        write_output(False, current)
        return 0

    url = (
        "https://github.com/akkirrai1337/hibiki/releases/download/"
        f"v{latest}/{linux['file']}"
    )
    sha256 = linux["sha256"]

    updated_manifest = re.sub(
        r"^(        url: )https://github\.com/akkirrai1337/hibiki/releases/download/[^\s]+$",
        lambda match: match.group(1) + url,
        manifest_text,
        count=1,
        flags=re.MULTILINE,
    )
    updated_manifest = re.sub(
        r"^(        sha256: )[0-9a-f]{64}$",
        lambda match: match.group(1) + sha256,
        updated_manifest,
        count=1,
        flags=re.MULTILINE,
    )
    if updated_manifest == manifest_text:
        raise SystemExit("manifest did not change")

    published = release.get("published_at")
    if published:
        date = datetime.fromisoformat(published.replace("Z", "+00:00")).date()
    else:
        date = datetime.now(timezone.utc).date()

    metainfo = METAINFO.read_text(encoding="utf-8")
    if f'<release version="{latest}"' not in metainfo:
        metainfo = metainfo.replace(
            "  <releases>\n",
            f'  <releases>\n    <release version="{latest}" date="{date.isoformat()}"/>\n',
            1,
        )
        METAINFO.write_text(metainfo, encoding="utf-8")

    readme = README.read_text(encoding="utf-8")
    readme = re.sub(
        r"(\| Версия \| )[^ |]+( \|)",
        lambda match: match.group(1) + latest + match.group(2),
        readme,
        count=1,
    )
    README.write_text(readme, encoding="utf-8")
    MANIFEST.write_text(updated_manifest, encoding="utf-8")

    print(f"updated {current} -> {latest} ({linux['file']})")
    write_output(True, latest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
