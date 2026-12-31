#!/usr/bin/env python3
"""Verify the marketplace feed is current and every package is valid."""
import base64
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_marketplace_catalog import build  # noqa: E402

DATA = ROOT / "api/_skills-data.js"
REQUIRED = ["slug", "name", "description", "version", "package_url", "updated_at"]


def main():
    expected = build()
    actual = DATA.read_text(encoding="utf-8")
    if actual != expected:
        print("FAIL api/_skills-data.js is stale; run scripts/build_marketplace_catalog.py")
        return 1
    payload = json.loads(actual[actual.index("{"):actual.rindex("}") + 1])
    skills = payload["skills"]
    packages = payload["packages"]
    catalog=json.loads((ROOT/"agent-pack/catalog/skills.json").read_text(encoding="utf-8"))
    entries={e["id"]:e for e in catalog["skills"]}
    if len(skills)!=len(entries) or not skills:
        print(f"FAIL feed/catalog mismatch feed={len(skills)} catalog={len(entries)}")
        return 1
    slugs = [s["slug"] for s in skills]
    if len(slugs) != len(set(slugs)) or set(slugs) != set(packages):
        print("FAIL slug/package mismatch")
        return 1
    for skill in skills:
        if list(skill.keys()) != REQUIRED:
            print(f"FAIL {skill.get('slug')}: fields {list(skill.keys())}")
            return 1
        if skill["package_url"] != f"https://atlas-lg.vercel.app/api/skills/{skill['slug']}.zip":
            print(f"FAIL {skill['slug']}: package_url")
            return 1
        pkg = packages[skill["slug"]]
        raw = base64.b64decode(pkg["base64"], validate=True)
        if len(raw) != pkg["bytes"] or hashlib.sha256(raw).hexdigest() != pkg["sha256"]:
            print(f"FAIL {skill['slug']}: package hash/size")
            return 1
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            names = zf.namelist()
            skill_files = [n for n in names if n.endswith("/SKILL.md") or n == "SKILL.md"]
            if skill_files != [f"{skill['slug']}/SKILL.md"]:
                print(f"FAIL {skill['slug']}: SKILL.md entries {skill_files}")
                return 1
            if any(n.startswith("/") or ".." in Path(n).parts for n in names):
                print(f"FAIL {skill['slug']}: unsafe zip path")
                return 1
            text = zf.read(skill_files[0]).decode("utf-8")
            entry=entries[skill["slug"]]
            required_text=[f"name: {skill['slug']}","## Checklist","## Completion gate","## Source, credit and license",entry["license"],entry["source_url"]]
            if not entry.get("pack_path"): required_text += [entry["pinned_ref"],entry["install_hint"],"does not redistribute"]
            if any(x not in text for x in required_text):
                print(f"FAIL {skill['slug']}: provenance/license/pin text missing")
                return 1
            if f"{skill['slug']}/LICENSE" not in names or f"{skill['slug']}/NOTICE.md" not in names:
                print(f"FAIL {skill['slug']}: LICENSE/NOTICE missing"); return 1
            prov_name=f"{skill['slug']}/references/atlas-entry.json"
            if prov_name not in names or json.loads(zf.read(prov_name)) != entry:
                print(f"FAIL {skill['slug']}: provenance entry mismatch")
                return 1
            if zf.testzip() is not None:
                print(f"FAIL {skill['slug']}: corrupt zip member")
                return 1
    print(f"marketplace catalog OK: {len(skills)} skills, packages valid, provenance/license/pins verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
