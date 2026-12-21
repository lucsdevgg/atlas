#!/usr/bin/env python3
"""Generate agent-pack/index/knowledge-index.json from the pack's Markdown sources.

The generated index is what bin/atlas.py searches. If the index is missing,
bin/atlas.py falls back to scanning the Markdown files directly, so a fresh
extraction of the zip still works.
"""
from collections import Counter
from pathlib import Path
import json
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
OUT = PACK / "index" / "knowledge-index.json"

VERSION_FILE = PACK / "version.json"


def _version_metadata() -> tuple:
    """Version and snapshot come from agent-pack/version.json — one source of truth."""
    try:
        data = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print(f"error: cannot read {VERSION_FILE.relative_to(ROOT)}", file=sys.stderr)
        raise SystemExit(2)
    return data.get("pack", "atlas-agent-pack"), data["version"], data["snapshot"]


PACK_NAME, VERSION, SNAPSHOT = _version_metadata()
WORD_RE = re.compile(r"[a-z0-9]+")

# Keep tokenization identical to agent-pack/bin/atlas.py: accent-folded,
# pt-BR + English stopwords, body terms indexed. The index, the live-scan
# fallback and the site demo must rank the same way.
STOPWORDS = frozenset("""
a an and are as at be been but by can do does for from had has have how i if in
into is it its me my no not of on or our so than that the their them then there
these they this to up us was we were what when where which who why will with you
your o e de do da dos das em no na nos nas um uma uns umas para por pelo pela
pelos pelas com sem que se como quando onde qual quais quem meu minha seu sua
isso isto esse essa este esta ao aos ser sao foi mais muito ja tambem ou mas
lhe lhes me te eu voce ele ela eles elas nosso nossa
""".split())


def normalize(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text or "")
    return folded.encode("ascii", "ignore").decode("ascii").lower()


def tokenize(text: str) -> list:
    return WORD_RE.findall(normalize(text))
URL_RE = re.compile(r"https?://[^\s)\]`]+")


def area_of(rel: str) -> str:
    if rel.startswith("professions/"):
        return "profession"
    if rel.startswith("protocols/"):
        return "protocol"
    if rel.startswith("knowledge/"):
        parts = rel.split("/")
        return "knowledge/" + parts[1] if len(parts) > 2 else "knowledge"
    if rel.startswith(".agents/"):
        return "skill"
    if rel.startswith("sources/"):
        return "sources"
    if rel.startswith("templates/"):
        return "template"
    return "orientation"


def md_title(text: str) -> str:
    for raw in text.splitlines():
        if raw.startswith("# "):
            return raw[2:].strip()
    return ""


def md_headings(text: str) -> list:
    heads = []
    for raw in text.splitlines():
        if raw.startswith("### "):
            heads.append(raw[4:].strip())
        elif raw.startswith("## "):
            heads.append(raw[3:].strip())
    return heads


def _truncate_words(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    window = text[:limit]
    # Prefer ending at a complete sentence over cutting mid-thought.
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", window)]
    ends = [e for e in ends if e >= 120]
    if ends:
        return window[:ends[-1]].strip()
    cut = window.rsplit(" ", 1)[0].rstrip(" ,;:")
    return (cut or window.rstrip()) + "..."


def md_summary(text: str, limit: int = 320) -> str:
    # Frontmatter is metadata, not prose: leaking raw `description: "..."` or
    # `title: "..."` lines into list/search output reads as a bug. Prefer the
    # parsed description when present; otherwise scan the body only.
    body = text
    fm = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if fm:
        body = text[fm.end():]
        dm = re.search(r"(?m)^description:\s*(.+)$", fm.group(1))
        if dm:
            desc = dm.group(1).strip().strip('"').strip("'")
            if len(desc) > 40:
                return _truncate_words(desc, limit)
    skip = ("#", "|", "-", "*", "```")
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith(skip):
            continue
        if re.match(r"^[A-Za-z_][\w-]*:\s", line):  # stray YAML-ish metadata
            continue
        clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line.lstrip("> ").strip())
        clean = re.sub(r"[*_`]", "", clean)
        if len(clean) > 40:
            return _truncate_words(clean, limit)
    return ""


def md_license(text: str) -> str:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if m:
        lm = re.search(r"(?m)^license:\s*(.+)$", m.group(1))
        if lm:
            return lm.group(1).strip()
    return "CC BY 4.0 (ATLAS original)"


def entry_from_file(path: Path) -> dict:
    rel = path.relative_to(PACK).as_posix()
    text = path.read_text(encoding="utf-8", errors="replace")
    headings = md_headings(text)
    kw = tokenize(md_title(text) + " " + " ".join(headings) + " " + path.stem.replace("-", " ").replace("_", " "))
    kw = [k for k in dict.fromkeys(kw) if len(k) > 3]
    body_counts = Counter(t for t in tokenize(text) if len(t) > 3 and t not in STOPWORDS)
    body_kw = [w for w, _ in sorted(body_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:40]]
    return {
        "id": rel[:-3] if rel.endswith(".md") else rel,
        "title": md_title(text) or rel,
        "area": area_of(rel),
        "path": rel,
        "summary": md_summary(text),
        "keywords": kw,
        "body_keywords": body_kw,
        "headings": headings[:8],
        "sources": [u.rstrip(".,;)") for u in URL_RE.findall(text)][:8],
        "license": md_license(text),
        "reviewed": SNAPSHOT,
    }


def registry_sources() -> list:
    reg = PACK / "sources" / "registry.md"
    out = []
    if not reg.is_file():
        return out
    for line in reg.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| S"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        link = re.search(r"\((https?://[^)]+)\)", cells[1])
        out.append({
            "id": cells[0],
            "title": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cells[1]),
            "url": link.group(1) if link else "",
            "type": cells[2],
            "accessed": cells[3],
            "notes": cells[4],
        })
    return out


def build_index() -> dict:
    # `skills/` is a generated web-safe mirror of `.agents/skills/`, kept only
    # because static hosts skip dot-directories. Indexing both would duplicate
    # every skill entry.
    def indexed(path: Path) -> bool:
        rel_parts = path.relative_to(PACK).parts
        return not (rel_parts and rel_parts[0] == "skills")

    entries = [entry_from_file(p) for p in sorted(PACK.rglob("*.md")) if indexed(p)]
    catalog = PACK / "catalog" / "skills.json"
    skills = []
    if catalog.is_file():
        skills = json.loads(catalog.read_text(encoding="utf-8")).get("skills", [])
    return {
        "pack": PACK_NAME,
        "version": VERSION,
        "generated": SNAPSHOT,
        "note": "Generated index. Read-only. Knowledge snapshot; verify volatile facts against the listed sources.",
        "entries": entries,
        "skills": skills,
        "sources": registry_sources(),
    }


def main() -> int:
    index = build_index()
    rendered = json.dumps(index, indent=2, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        # Freshness check must not mutate the tree it is checking.
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != rendered:
            print("knowledge-index.json is OUT OF DATE (run: python3 scripts/build_knowledge_index.py)")
            return 1
        print(f"knowledge-index.json is current ({len(index['entries'])} entries, "
              f"{len(index['skills'])} catalog skills, {len(index['sources'])} sources)")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(rendered, encoding="utf-8")
    print(f"Built {OUT.relative_to(ROOT)}: {len(index['entries'])} entries, {len(index['skills'])} catalog skills, {len(index['sources'])} sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
