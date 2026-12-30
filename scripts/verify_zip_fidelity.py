#!/usr/bin/env python3
"""Verify that agent-pack.zip is byte-identical to the agent-pack/ folder.

The zip is the downloadable artifact; if it drifts from the source folder,
visitors get stale or wrong content. Runs in CI via scripts/check_all.sh.

The zip is gitignored (never committed), so production gets it from the
vercel.json buildCommand, which zips agent-pack/ at deploy time. This check
therefore also simulates that exact buildCommand in a temp directory: a
missing local zip must never be a vacuous pass while /agent-pack.zip 404s
in production (that is exactly what happened when deploys moved to git).
Post-deploy proof is scripts/smoke_production_zip.py.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
ZIP = ROOT / "agent-pack.zip"  # generated artifact; not committed (see RELEASE.md)

EXCLUDE_PARTS = {"__pycache__", ".DS_Store"}


def folder_files() -> dict:
    out = {}
    for path in sorted(PACK.rglob("*")):
        if not path.is_file() or any(part in EXCLUDE_PARTS for part in path.parts):
            continue
        out[path.relative_to(PACK).as_posix()] = path.read_bytes()
    return out


def compare(zip_path: Path, folder: dict) -> list:
    with ZipFile(zip_path) as archive:
        zipped = {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}
    errors = []
    only_zip = sorted(set(zipped) - set(folder))
    only_disk = sorted(set(folder) - set(zipped))
    differing = sorted(k for k in set(zipped) & set(folder) if zipped[k] != folder[k])
    if only_zip:
        errors.append(f"in zip but not in folder: {', '.join(only_zip[:5])}")
    if only_disk:
        errors.append(f"in folder but not in zip: {', '.join(only_disk[:5])}")
    if differing:
        errors.append(f"content differs: {', '.join(differing[:5])}")
    # Root-ready: no single top-level directory wrapping the pack.
    if not [n for n in zipped if "/" not in n]:
        errors.append("zip has no root-level files; it must unpack directly into a workspace")
    return errors


def check_deploy_build(folder: dict) -> list:
    """Run the vercel.json buildCommand exactly as production will."""
    errors = []
    try:
        cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return [f"vercel.json unreadable: {exc}"]
    cmd = cfg.get("buildCommand")
    # Exact match only: this command runs with shell=True below, so a
    # substring check would execute arbitrary extra shell commands.
    if cmd != 'python3 -c "import shutil;shutil.make_archive(\'agent-pack\',\'zip\',\'agent-pack\',\'.\')"':
        return ["vercel.json buildCommand must be exactly the zip-generating "
                "command; production /agent-pack.zip would 404 (zip is gitignored)"]
    ignore = ROOT / ".vercelignore"
    if ignore.is_file():
        for line in ignore.read_text(encoding="utf-8").splitlines():
            if line.strip() in ("agent-pack.zip", "/agent-pack.zip", "*.zip",
                                "agent-pack.*", "agent-pack*"):
                errors.append(".vercelignore excludes agent-pack.zip; "
                              "production /agent-pack.zip would 404")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(PACK, work / "agent-pack",
                        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"))
        proc = subprocess.run(cmd, shell=True, cwd=work,
                              capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            errors.append(f"buildCommand failed ({proc.returncode}): "
                          f"{(proc.stderr or proc.stdout).strip()[:300]}")
        elif not (work / "agent-pack.zip").is_file():
            errors.append("buildCommand ran but produced no agent-pack.zip")
        else:
            errors += [f"deploy zip: {e}" for e in compare(work / "agent-pack.zip", folder)]
    return errors


def main() -> int:
    folder = folder_files()
    errors = check_deploy_build(folder)
    if ZIP.is_file():
        errors += [f"local zip: {e}" for e in compare(ZIP, folder)]
    if errors:
        print("agent-pack.zip is NOT in sync with agent-pack/:")
        for err in errors:
            print(f"- {err}")
        print("\nRebuild with: python3 scripts/build_agent_pack.py")
        return 1
    print(f"agent-pack.zip matches agent-pack/ ({len(folder)} files, root-ready; "
          "deploy buildCommand simulated OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
