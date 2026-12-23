#!/usr/bin/env python3
"""Dependency-free structural validation for the ATLAS agent pack."""
from __future__ import annotations

from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
errors: list[str] = []

# Mirrors REQUIRED in agent-pack/bin/atlas.py, plus the generated index:
# the repo validator requires the committed index, while `atlas.py verify`
# deliberately tolerates its absence (live-scan fallback). That is the only
# intended difference between the two lists.
required = [
    "AGENTS.md",
    "README.md",
    "version.json",
    "LICENSE",
    ".agents/skills/atlas-consult/SKILL.md",
    ".agents/skills/atlas-web-studio/SKILL.md",
    "bin/atlas.py",
    "bin/atlas-mcp.py",
    "index/knowledge-index.json",
    "catalog/skills.json",
    "knowledge/index.md",
    "knowledge/agent-systems/local-runtime.md",
    "protocols/task-lifecycle.md",
    "protocols/research-routing.md",
    "protocols/skill-discovery.md",
    "protocols/context-management.md",
    "protocols/security-and-consent.md",
    "protocols/verification-and-evals.md",
    "protocols/agent-awareness.md",
    "protocols/token-economy.md",
    "protocols/atlas-compact.md",
    "templates/capability-inventory.md",
    "templates/handoff.md",
    "templates/verification-report.md",
    "CHANGELOG.md",
    "llms.txt",
    "sources/registry.md",
    "evals/manager-cases.json",
]
for rel in required:
    if not (PACK / rel).is_file():
        errors.append(f"Missing required pack file: {rel}")

# version.json is the single source of truth; the generated index must match it.
try:
    version_data = json.loads((PACK / "version.json").read_text(encoding="utf-8"))
    for key in ("pack", "version", "snapshot"):
        if not version_data.get(key):
            errors.append(f"version.json: missing {key}")
except (json.JSONDecodeError, OSError) as exc:
    version_data = {}
    errors.append(f"version.json is unreadable: {exc}")

# Local runtime: both bin/ scripts must compile, and the generated index must
# be valid JSON whose entries resolve to real files.
for rel in ("bin/atlas.py", "bin/atlas-mcp.py"):
    path = PACK / rel
    if path.is_file():
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except SyntaxError as exc:
            errors.append(f"Syntax error in {rel}: {exc}")

index_path = PACK / "index" / "knowledge-index.json"
if index_path.exists():
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
        entries = index.get("entries", [])
        if not entries:
            errors.append("knowledge-index.json: no entries")
        if version_data:
            if index.get("version") != version_data.get("version"):
                errors.append(
                    f"knowledge-index.json version {index.get('version')!r} != version.json {version_data.get('version')!r} (regenerate the index)"
                )
            if index.get("generated") != version_data.get("snapshot"):
                errors.append(
                    f"knowledge-index.json snapshot {index.get('generated')!r} != version.json snapshot {version_data.get('snapshot')!r} (regenerate the index)"
                )
        ids = [e.get("id") for e in entries]
        if len(ids) != len(set(ids)):
            errors.append("knowledge-index.json: duplicate entry ids")
        for entry in entries:
            rel = entry.get("path", "")
            if not rel or rel.startswith("/") or not (PACK / rel).is_file():
                errors.append(f"knowledge-index.json: entry path does not resolve: {rel!r}")
        for skill in index.get("skills", []):
            for key in ("id", "name", "title", "source_url", "license", "kind"):
                if not skill.get(key):
                    errors.append(f"knowledge-index.json: catalog skill missing {key}: {skill.get('id', '?')}")
        for source in index.get("sources", []):
            if not source.get("id") or not source.get("url", "").startswith("http"):
                errors.append(f"knowledge-index.json: source missing id/url: {source.get('id', '?')}")
    except json.JSONDecodeError as exc:
        errors.append(f"knowledge-index.json is not valid JSON: {exc}")
else:
    errors.append("Missing generated index: index/knowledge-index.json (run scripts/build_knowledge_index.py)")

catalog_path = PACK / "catalog" / "skills.json"
if catalog_path.exists():
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        kinds = set(catalog.get("kinds", {}))
        seen_ids = set()
        for skill in catalog.get("skills", []):
            sid = skill.get("id", "?")
            if sid in seen_ids:
                errors.append(f"catalog/skills.json: duplicate id: {sid}")
            seen_ids.add(sid)
            for key in ("id", "name", "title", "kind", "source_url", "license", "risk", "install_hint"):
                if not skill.get(key):
                    errors.append(f"catalog/skills.json: skill missing {key}: {sid}")
            if kinds and skill.get("kind") not in kinds:
                errors.append(f"catalog/skills.json: unknown kind {skill.get('kind')!r} for {sid}")
            # Local (ATLAS original) entries must resolve to a real pack note.
            if skill.get("kind") in ("protocol", "atlas-skill", "profession"):
                rel = skill.get("pack_path", "")
                if not rel or not (PACK / rel).is_file():
                    errors.append(f"catalog/skills.json: local entry path does not resolve: {sid} -> {rel!r}")
            else:
                if not str(skill.get("source_url", "")).startswith("http"):
                    errors.append(f"catalog/skills.json: third-party entry needs an https source_url: {sid}")
                # External references must be pinned to what was actually
                # looked at, with a re-verification date. A moving target
                # with a stale license claim is how catalogs rot.
                for key in ("pinned_ref", "license_verified", "reverify_due"):
                    if not skill.get(key):
                        errors.append(f"catalog/skills.json: external entry missing {key}: {sid}")
                # source_paths, when declared, scopes the installer to the
                # audited folders; it must stay inside the repo.
                sp = skill.get("source_paths")
                if sp is not None:
                    if not isinstance(sp, list) or not sp or not all(
                            isinstance(x, str) and x and not x.startswith(("/", "\\"))
                            and ".." not in x.split("/") for x in sp):
                        errors.append(f"catalog/skills.json: invalid source_paths: {sid} -> {sp!r}")
    except json.JSONDecodeError as exc:
        errors.append(f"catalog/skills.json is not valid JSON: {exc}")

# Every SKILL.md under .agents/skills/ must have valid frontmatter whose
# `name` matches its directory. Previously only atlas-consult was checked.
skills_root = PACK / ".agents" / "skills"
for skill in sorted(skills_root.glob("*/SKILL.md")) if skills_root.is_dir() else []:
    text = skill.read_text(encoding="utf-8")
    dirname = skill.parent.name
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        errors.append(f"{dirname}/SKILL.md: missing YAML frontmatter")
        continue
    front = match.group(1)
    name = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", front)
    desc = re.search(r"(?m)^description:\s*(.+(?:\n  .+)*)", front)
    if not name or name.group(1) != dirname:
        errors.append(f"{dirname}/SKILL.md: name must be {dirname} and match its directory")
    if not desc or not desc.group(1).strip():
        errors.append(f"{dirname}/SKILL.md: description is missing")
    elif len(desc.group(1).replace("\n  ", " ")) > 1024:
        errors.append(f"{dirname}/SKILL.md: description exceeds 1024 characters")
    # Description is the trigger: it must say when NOT to use the skill,
    # or a weak model fires it everywhere (or nowhere).
    if desc and not re.search(r"do not|não use|nao use", desc.group(1), re.I):
        errors.append(f"{dirname}/SKILL.md: description must state when not to use it")
    for rel in re.findall(r"`((?:\.\.?/)[^`]+\.md)`", text):
        target = (skill.parent / rel).resolve()
        if not target.is_file():
            errors.append(f"Broken skill reference in {dirname}: {rel}")

cases = PACK / "evals/manager-cases.json"
if cases.exists():
    try:
        data = json.loads(cases.read_text(encoding="utf-8"))
        ids = [case["id"] for case in data["cases"]]
        if len(ids) != len(set(ids)):
            errors.append("Evaluation case IDs must be unique")
        for case in data["cases"]:
            if not case.get("prompt") or not case.get("expected"):
                errors.append(f"Evaluation case incomplete: {case.get('id', 'unknown')}")
        # The fixture was stuck at 0.1.0 through two releases because nothing
        # compared it to version.json. Keep every declared pack version honest.
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        errors.append(f"Invalid evaluation JSON: {exc}")

# Any JSON file that declares a pack version must agree with version.json.
# This covers the eval fixture and anything added later.
for path in PACK.rglob("*.json"):
    if path.name in ("knowledge-index.json", "version.json"):
        continue  # checked separately above
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        continue
    if not isinstance(data, dict):
        continue
    for key in ("pack_version",):
        if key in data and version_data and data[key] != version_data.get("version"):
            errors.append(
                f"{path.relative_to(PACK)} {key} {data[key]!r} != version.json {version_data.get('version')!r}"
            )

# The single entry surface: bootstrap + thin pointers + machine index.
for rel in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "BOOTSTRAP.md",
            "llms.txt", "CHANGELOG.md", "COMPATIBILITY.md",
            ".github/muse-instructions.md"):
    if not (ROOT / rel).is_file():
        errors.append(f"Missing entry file: {rel}")
agents_md = ROOT / "AGENTS.md"
if agents_md.is_file() and len(agents_md.read_text(encoding="utf-8").splitlines()) > 200:
    errors.append("AGENTS.md bootstrap exceeds 200 lines (load-on-demand is the point)")
claude_md = ROOT / "CLAUDE.md"
if claude_md.is_file() and "@AGENTS.md" not in claude_md.read_text(encoding="utf-8"):
    errors.append("CLAUDE.md must import AGENTS.md (@AGENTS.md), not copy it")

# Check explicit relative Markdown links; ignore anchor-only links and external URLs.
for path in PACK.rglob("*.md"):
    source = path.read_text(encoding="utf-8")
    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", source):
        target = target.split("#", 1)[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (path.parent / target).resolve().exists():
            errors.append(f"Broken Markdown link in {path.relative_to(PACK)}: {target}")

if errors:
    print("ATLAS pack validation FAILED:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"ATLAS pack validation passed: {len(required)} required files, local runtime (CLI + MCP + index + catalog), skill metadata, eval JSON, and local Markdown links.")
