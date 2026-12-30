#!/usr/bin/env python3
"""Post-deploy smoke: production /agent-pack.zip must really serve the pack.

Usage: python3 scripts/smoke_production_zip.py [url]
Default url: https://atlas-lg.vercel.app/agent-pack.zip
No skip mode: any failure exits non-zero.
"""
import io
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
URL = sys.argv[1] if len(sys.argv) > 1 else "https://atlas-lg.vercel.app/agent-pack.zip"
ROOT_FILES = {"AGENTS.md", "README.md", "llms.txt", "CHANGELOG.md", "LICENSE", "version.json"}


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "atlas-smoke/1", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status, ctype, data = resp.status, resp.headers.get_content_type(), resp.read()
    except urllib.error.HTTPError as exc:
        print(f"SMOKE FAIL {URL}: HTTP {exc.code}")
        return 1
    except urllib.error.URLError as exc:
        print(f"SMOKE FAIL {URL}: {exc.reason}")
        return 1
    errors = []
    if status != 200:
        errors.append(f"HTTP {status}")
    if ctype != "application/zip":
        errors.append(f"Content-Type {ctype!r}, expected application/zip")
    names, version, start_sheet = [], None, False
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            names = [n for n in archive.namelist() if not n.endswith("/")]
            version = json.loads(archive.read("version.json"))["version"]
            start_sheet = b"ABSS" in archive.read("llms.txt")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"zip unreadable: {exc}")
    missing = sorted(ROOT_FILES - set(names))
    if missing:
        errors.append(f"missing root files: {', '.join(missing)}")
    # Full file set vs the local pack: a stale same-version zip must fail.
    pack = ROOT / "agent-pack"
    local_files = {q.relative_to(pack).as_posix() for q in pack.rglob("*")
                   if q.is_file() and "__pycache__" not in q.parts and q.name != ".DS_Store"}
    if set(names) != local_files:
        errors.append(f"file set differs from local agent-pack/ "
                      f"(only zip: {sorted(set(names) - local_files)[:3]}, "
                      f"only local: {sorted(local_files - set(names))[:3]})")
    local = json.loads((ROOT / "agent-pack" / "version.json").read_text(encoding="utf-8"))
    if version != local["version"]:
        errors.append(f"zip version {version!r} != local {local['version']!r}")
    if not start_sheet:
        errors.append("llms.txt inside zip has no start-sheet ABSS marker")
    if errors:
        print(f"SMOKE FAIL {URL}: " + "; ".join(errors))
        return 1
    print(f"SMOKE OK {URL}: 200 application/zip, {len(data)} bytes, "
          f"{len(names)} files, version {version}, start sheet present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
