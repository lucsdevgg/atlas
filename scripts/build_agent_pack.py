#!/usr/bin/env python3
"""Rebuild the search index, then build a root-ready zip of the ATLAS agent pack."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
OUT = ROOT / "agent-pack.zip"

subprocess.run([sys.executable, str(ROOT / "scripts" / "build_knowledge_index.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skill_mirror.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "scripts" / "build_marketplace_catalog.py")], check=True)

EXCLUDE_PARTS = {"__pycache__", ".DS_Store"}
with ZipFile(OUT, "w", ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sorted(PACK.rglob("*")):
        if not path.is_file() or any(part in EXCLUDE_PARTS for part in path.parts):
            continue
        archive.write(path, path.relative_to(PACK).as_posix())
print(f"Built {OUT.name}: {sum(1 for p in PACK.rglob('*') if p.is_file() and not any(part in EXCLUDE_PARTS for part in p.parts))} files")
