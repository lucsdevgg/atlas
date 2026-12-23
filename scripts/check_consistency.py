#!/usr/bin/env python3
"""Cross-surface consistency audit for ATLAS.

The pack has one source of truth per fact (agent-pack/version.json for the
version, agent-pack/catalog/skills.json for the catalog,
agent-pack/index/knowledge-index.json for notes/sources) but many surfaces
repeat those facts in prose: READMEs, the homepage template, HOW-IT-WORKS,
llms.txt, publish.py, package.json. Those repetitions drifted repeatedly
(social preview stuck on 0.7.9, repo description on 0.7.8 wording,
HOW-IT-WORKS on 33 notes, homepage still claiming read-only/no-network
after `atlas install` shipped). This check fails when a surface disagrees
with the source, so the drift is caught in check_all instead of by a human
noticing months later.

Historical documents are exempt: CHANGELOG.md (it records old versions on
purpose), COMPATIBILITY.md (dated test rows), docs/archive/, docs/superpowers/
(plans/specs written at a point in time).

Exit 0 = consistent. Exit 1 = drift, with one line per problem.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
problems: list[str] = []


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.exists():
        problems.append(f"{rel}: missing")
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def expect(rel: str, text: str, needle: str, why: str) -> None:
    if needle not in text:
        problems.append(f"{rel}: expected {needle!r} ({why})")


def forbid(rel: str, text: str, pattern: str, why: str) -> None:
    for m in re.finditer(pattern, text):
        line = text[: m.start()].count("\n") + 1
        problems.append(f"{rel}:{line}: stale {m.group(0)!r} ({why})")


def main() -> int:
    version = json.loads(read("agent-pack/version.json"))["version"]
    catalog = json.loads(read("agent-pack/catalog/skills.json"))["skills"]
    index = json.loads(read("agent-pack/index/knowledge-index.json"))
    notes = len(index["entries"])
    sources = len(index["sources"])
    entries = len(catalog)
    pinned = sum(1 for e in catalog if e.get("pinned_ref"))

    # package.json must carry the same version as version.json.
    pkg = json.loads(read("package.json"))
    if pkg.get("version") != version:
        problems.append(
            f"package.json: version {pkg.get('version')!r} != version.json {version!r}"
        )

    # Surfaces that state the current pack version in prose.
    for rel in ["AGENTS.md", "README.md", "llms.txt", "agent-pack/llms.txt"]:
        text = read(rel)
        if text and version not in text:
            problems.append(f"{rel}: does not mention current version {version}")

    # Count claims that must match the real catalog/index.
    readme = read("README.md")
    expect("README.md", readme, f"{entries} entries", "catalog size")
    expect("README.md", readme, f"{sources} registered sources", "source count")

    template = read("site/index.template.html")
    expect(
        "site/index.template.html",
        template,
        f"{pinned} external entries",
        "pinned installable count",
    )
    expect(
        "site/index.template.html",
        template,
        f">{pinned}</span>",
        "pinned stat number",
    )

    how = read("HOW-IT-WORKS.md")
    expect("HOW-IT-WORKS.md", how, f"For {notes} notes", "note count")

    # Claims invalidated by `atlas install` (0.9.0): the pack is no longer
    # read-only, and install does use the network and write to disk.
    # Scoped to whole-pack claims; "read-only MCP/queries" stays legal.
    for rel in ["site/index.template.html", "scripts/publish.py", "README.md"]:
        text = read(rel)
        forbid(rel, text, r"of which unreleased", "no unreleased entries on main")
        forbid(rel, text, r"<span>Read-only</span>", "pack installs now")
        forbid(rel, text, r'"a read-only CLI', "CLI installs now")
        forbid(
            rel,
            text,
            r'spec-key">network calls</span><span class="spec-val ok">0<',
            "install fetches over the network",
        )
        forbid(
            rel,
            text,
            r'spec-key">writes to disk</span><span class="spec-val ok">none<',
            "install writes to disk",
        )

    # Old version numbers must not pose as current on live surfaces.
    # (CHANGELOG/COMPATIBILITY/archive are historical and exempt.)
    old = re.compile(r"\b0\.[0-8]\.\d+\b")
    for rel in [
        "site/index.template.html",
        "scripts/publish.py",
        "HOW-IT-WORKS.md",
        "llms.txt",
        "agent-pack/llms.txt",
    ]:
        text = read(rel)
        for m in old.finditer(text):
            if m.group(0) != version:
                line = text[: m.start()].count("\n") + 1
                problems.append(
                    f"{rel}:{line}: old version {m.group(0)!r} on a live surface "
                    f"(current is {version})"
                )

    if problems:
        print("Consistency drift found:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(
        f"Consistent: pack {version}, {notes} notes, {entries} catalog entries "
        f"({pinned} pinned external), {sources} sources, across all live surfaces."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
