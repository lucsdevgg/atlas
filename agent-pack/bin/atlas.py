#!/usr/bin/env python3
"""ATLAS local query CLI — stdlib-only interface over the agent pack.

Runs inside an agent's sandbox or on the user's machine. No account,
database, or hosted service is required. ATLAS is not a chatbot
and does not answer questions by itself: this tool only retrieves pack
content so the agent can read it, cite it, and act on it. The one
command that writes (and the only one that uses the network) is
`install`, which downloads a catalog skill at its audited pinned ref
and copies it into a skills directory.

Commands:
  now                   current date/time from this machine's clock
                        (--tz <IANA zone> to convert; live endpoint in clock.json)
  list                  list indexed pack entries (--area to filter)
  search <query>        ranked search over the local knowledge index
  read <id|path>        print one entry's full Markdown
  skills find <query>   search the vetted external-skill catalog
  skills list           list the external-skill catalog
  install <id>...       install catalog skills at their pinned ref
  install --recommended install the recommended core set
  config                show the saved install mode
  config install-mode <auto|ask|catalog>
                        choose once how install behaves (change anytime)
  sources               list registered external sources and licenses
  verify                structural self-check of the pack
  mcp-config            print an MCP client config for the local stdio server
  version               print pack version and snapshot date

Every command accepts --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import unicodedata
import urllib.error
from datetime import datetime, timezone
import urllib.request
from collections import Counter
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]


def _load_version_metadata() -> tuple:
    """Read pack/version.json; report honestly when it is missing or broken.

    Returning a made-up version would be exactly the kind of unsupported claim
    this pack forbids, so an unreadable version.json yields "unknown" rather
    than a plausible-looking string.
    """
    unknown = ("atlas-agent-pack", "unknown", "unknown")
    meta = PACK_ROOT / "version.json"
    if not meta.is_file():
        return unknown
    try:
        data = json.loads(meta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return unknown
    if not isinstance(data, dict):
        return unknown
    return (
        data.get("pack") or unknown[0],
        data.get("version") or unknown[1],
        data.get("snapshot") or unknown[2],
    )


PACK_NAME, PACK_VERSION, SNAPSHOT_DATE = _load_version_metadata()

REQUIRED = [
    "AGENTS.md",
    "README.md",
    "version.json",
    "LICENSE",
    ".agents/skills/atlas-consult/SKILL.md",
    ".agents/skills/atlas-web-studio/SKILL.md",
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
    "sources/registry.md",
    "catalog/skills.json",
    "CHANGELOG.md",
    "llms.txt",
    "clock.json",
    "bin/atlas.py",
    "bin/atlas-mcp.py",
    "evals/manager-cases.json",
]

WORD_RE = re.compile(r"[a-z0-9]+")


def normalize(text: str) -> str:
    """Lowercase and fold accents: "Verificação" -> "verificacao".

    Queries arrive in Portuguese as often as in English; ASCII-only
    tokenization silently dropped every accented word.
    """
    folded = unicodedata.normalize("NFKD", text or "")
    return folded.encode("ascii", "ignore").decode("ascii").lower()
URL_RE = re.compile(r"https?://[^\s)\]`]+")


# ---------------------------------------------------------------------------
# Pack loading and indexing (generated index with live-scan fallback)
# ---------------------------------------------------------------------------

def default_pack() -> Path:
    return Path(__file__).resolve().parents[1]


def within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


# Directories that must never be indexed even if they exist inside the pack
# (vendored dependencies, VCS metadata, caches). Keeps the live-scan fallback
# from surfacing unrelated third-party files as if they were ATLAS knowledge.
SCAN_SKIP_PARTS = {
    "node_modules", ".git", "__pycache__", ".venv", "venv",
    "dist", "build", ".mypy_cache", ".pytest_cache",
}


def safe_pack_file(pack: Path, rel: str) -> Path | None:
    """Resolve a pack-relative path, rejecting escapes and symlinks.

    Returns None unless the path stays inside the pack and is a regular file.
    Symlinks are refused outright: the pack is a reviewed, static snapshot,
    so a link pointing outside it can only be an escape or an accident.
    """
    if not rel or rel.startswith(("/", "\\")):
        return None
    candidate = pack / rel
    try:
        if candidate.is_symlink():
            return None
        resolved = candidate.resolve()
        root = pack.resolve()
        resolved.relative_to(root)
    except (OSError, ValueError):
        return None
    if not resolved.is_file():
        return None
    return resolved


def scan_pack(pack: Path) -> dict:
    entries = []
    for path in sorted(pack.rglob("*.md")):
        try:
            rel_parts = path.relative_to(pack).parts
        except ValueError:
            continue
        if any(part in SCAN_SKIP_PARTS for part in rel_parts):
            continue
        if path.is_symlink() or not within(path, pack):
            continue
        entries.append(entry_from_file(pack, path))
    return {
        "pack": "atlas-agent-pack",
        "version": PACK_VERSION,
        "generated": SNAPSHOT_DATE,
        "entries": entries,
        "skills": load_catalog(pack),
        "sources": parse_registry_sources(pack),
    }


# Query terms and document text rarely share an exact surface form: a user asks
# "how do I verify" while the note says "verification". Pure substring matching
# silently loses most of the corpus (measured: "verify" found 4 of the 11 notes
# that "verif" finds). This is a deliberately small suffix-stripper, not a real
# stemmer -- it must stay predictable, explainable, and identical to the
# browser demo. It only strips endings that never change the meaning of the root.
_SUFFIXES = (
    # Longest first: "verification" must lose "ation" whole, not just "ion".
    # Portuguese endings included so "verificacoes"/"testando" share a root.
    "ificacoes", "ificacao", "ications", "ication", "acoes", "acao",
    "amentos", "amento", "idades", "idade", "mente", "ando", "endo", "indo",
    "ados", "adas", "ado", "ada", "ations", "ation", "ements", "ement",
    "ings", "ing", "ities", "ity", "ives", "ive", "ions", "ion",
    "ers", "er", "ied", "ies", "es", "ed", "ly", "al", "ic", "s",
)

# A few English verbs form their noun with a spelling change that no suffix rule
# recovers: "verify" -> "verification", "apply" -> "application". Folding these
# by hand is honest and bounded; a real stemmer would be a new dependency.
_IRREGULAR = {"verify": "verif", "applies": "appli", "apply": "appli",
              "satisfy": "satis", "specify": "specif", "qualify": "qualif",
              "escalate": "escal", "escalation": "escal"}


def stem(word: str) -> str:
    """Reduce a word to a comparable root, conservatively."""
    w = normalize(word)
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if len(w) <= 3:
        return w
    for suffix in _SUFFIXES:
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[: -len(suffix)]
    return w


def tokenize(text: str) -> list:
    return WORD_RE.findall(normalize(text))


# Substring matching makes short function words catastrophic: the token "i"
# occurs inside 33 of 33 notes, so a query like "how do I verify" is dominated
# by noise instead of the one word that matters. Drop them from queries.
_STOPWORDS = frozenset("""
a an and are as at be been but by can do does for from had has have how i if in
into is it its me my no not of on or our so than that the their them then there
these they this to up us was we were what when where which who why will with you
your
o e de do da dos das em no na nos nas um uma uns umas para por pelo pela
pelos pelas com sem que se como quando onde qual quais quem meu minha seu
sua isso isto esse essa este esta ao aos ser sao foi mais muito ja tambem
ou mas lhe lhes me te eu voce ele ela eles elas nosso nossa
""".split())
# Curated pt-BR <-> English synonyms. The owner and his agents work in
# Portuguese; the pack is written mostly in English. Without this map a query
# like "verificação" finds nothing, which is a daily-use failure, not a detail.
# Keys and values are accent-folded. Keep this map identical in
# scripts/build_knowledge_index.py (indexing) and site/index.template.html
# (browser demo): the three searches must agree.
SYNONYMS = {
    "verificacao": ["verification", "verify"], "verificar": ["verify", "verification"],
    "verification": ["verificacao"], "acessibilidade": ["accessibility"], "acessivel": ["accessibility", "accessible"],
    "accessible": ["acessivel", "acessibilidade"],
    "accessibility": ["acessibilidade"], "conscientizacao": ["awareness", "capabilities"],
    "awareness": ["conscientizacao"], "capacidades": ["capabilities", "capability"],
    "memoria": ["memory", "state", "handoff"], "memory": ["memoria"],
    "estado": ["state"], "orcamento": ["budget", "context"],
    "parada": ["stop", "escalation"], "escalacao": ["escalation"],
    "seguranca": ["security"], "security": ["seguranca"],
    "consentimento": ["consent"], "pesquisa": ["research"],
    "research": ["pesquisa"], "busca": ["search", "discovery"],
    "habilidade": ["skill"], "habilidades": ["skills"],
    "site": ["website", "web"], "pagina": ["page", "website"],
    "desenho": ["design"], "depurar": ["debug", "debugging"],
    "teste": ["test", "testing"], "testes": ["tests", "testing"],
    "erro": ["error"], "modelo": ["model"], "fraco": ["weak"],
    "agente": ["agent"], "agentes": ["agents"], "catalogo": ["catalog"],
    "catalog": ["catalogo"], "indice": ["index"], "fonte": ["source"],
    "fontes": ["sources"], "licenca": ["license"], "contexto": ["context"],
    "tarefa": ["task"], "planejamento": ["planning", "plan"],
    "revisao": ["review"], "desempenho": ["performance"],
    "velocidade": ["performance", "speed"], "privacidade": ["privacy"],
    "segredo": ["secret", "secrets"], "injecao": ["injection"],
    "aprovacao": ["approval", "consent"], "atualizacao": ["update", "upgrade"],
    "versao": ["version"], "instalacao": ["install"], "instalar": ["install"],
    "conhecimento": ["knowledge"], "orientacao": ["orientation", "guide"],
    "comecar": ["start", "bootstrap"], "inicio": ["start", "bootstrap"],
    "entrada": ["entry", "bootstrap", "start"], "orcamento-contexto": ["budget"],
    "economia": ["economy", "tokens", "budget"], "economy": ["economia"],
    "compacta": ["compact"], "compacto": ["compact"], "compact": ["compacta"],
    "lingua": ["language", "compact", "notation"],
    "linguagem": ["language", "notation", "compact"],
    "language": ["lingua", "linguagem"], "notacao": ["notation", "compact"],
    "notation": ["notacao"], "telegrafico": ["telegraphic", "compact"],
    "mapa": ["map"], "localizar": ["locate", "map", "search"],
    "siglas": ["abbreviations"], "cache": ["cache"],
    "ciclo": ["cycle", "loop"], "temporizador": ["timer"], "timer": ["temporizador"],
    "reclamacao": ["complaint", "reproduction"], "migracao": ["migration", "update"],
    "identidade": ["identity"], "autoria": ["authorship", "owner"],
    "dono": ["owner"], "silencioso": ["silent"], "pacote": ["package", "plugin"],
    "plugin": ["package"], "interoperavel": ["interoperable"],
    "pergunta": ["question"], "aberta": ["open"], "retorno": ["callback"],
}



def query_tokens(text: str) -> list:
    """Tokens from a user query, noise removed, synonyms expanded."""
    out = []
    for t in tokenize(text):
        if t in _STOPWORDS:
            continue
        for expanded in [t] + SYNONYMS.get(t, []):
            if expanded not in out:
                out.append(expanded)
    return out


def tokenize_stemmed(text: str) -> list:
    return [stem(t) for t in tokenize(text)]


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


def entry_from_file(pack: Path, path: Path) -> dict:
    rel = path.relative_to(pack).as_posix()
    text = path.read_text(encoding="utf-8", errors="replace")
    headings = md_headings(text)
    kw = tokenize(md_title(text) + " " + " ".join(headings) + " " + path.stem.replace("-", " ").replace("_", " "))
    kw = [k for k in dict.fromkeys(kw) if len(k) > 3]
    # Body terms: title/heading metadata alone missed most of each note.
    # The 40 most frequent meaningful body words are indexed at low weight,
    # so a term that only appears mid-note is still findable.
    body_counts = Counter(
        t for t in tokenize(text) if len(t) > 3 and t not in _STOPWORDS
    )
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
        "reviewed": SNAPSHOT_DATE,
    }


def parse_registry_sources(pack: Path) -> list:
    reg = pack / "sources" / "registry.md"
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


def load_catalog(pack: Path) -> list:
    cat = pack / "catalog" / "skills.json"
    if cat.is_file():
        try:
            skills = json.loads(cat.read_text(encoding="utf-8")).get("skills", [])
        except (json.JSONDecodeError, OSError, AttributeError):
            return []
        if isinstance(skills, list):
            return [s for s in skills if isinstance(s, dict) and s.get("id")]
    return []


def load_index(pack: Path) -> dict:
    idx = pack / "index" / "knowledge-index.json"
    if idx.is_file():
        try:
            data = json.loads(idx.read_text(encoding="utf-8"))
            entries = data.get("entries") if isinstance(data, dict) else None
            # Validate the schema we rely on: a malformed or hand-edited
            # index must fall back to scanning, never crash a command.
            if (
                isinstance(entries, list)
                and entries
                and all(
                    isinstance(e, dict)
                    and isinstance(e.get("id"), str)
                    and isinstance(e.get("path"), str)
                    for e in entries
                )
            ):
                if not isinstance(data.get("skills"), list):
                    data["skills"] = load_catalog(pack)
                if not isinstance(data.get("sources"), list):
                    data["sources"] = parse_registry_sources(pack)
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return scan_pack(pack)


# ---------------------------------------------------------------------------
# Read-only API (shared with bin/atlas-mcp.py)
# ---------------------------------------------------------------------------

def score_entry(entry: dict, tokens: list) -> int:
    """Rank one entry against query tokens.

    Each token is matched at word level, not by raw substring, so "verify" no
    longer hits every note containing "verifiable". A token that matches a
    document's own word form scores full weight; matching only through the
    shared stem scores a little less. Both are word-level comparisons, which is
    what makes the stem useful without letting a near-miss outrank a real hit.

    Field weights, highest first: title 6, keywords 4, area 2, headings 2,
    summary 2. A field contributes once per token, using the best form available.
    """
    fields = {
        "title": (entry.get("title", ""), 6),
        "keywords": (" ".join(entry.get("keywords", [])), 4),
        "area": (entry.get("area", ""), 2),
        "headings": (" ".join(entry.get("headings", [])), 2),
        "summary": (entry.get("summary", ""), 2),
        "body": (" ".join(entry.get("body_keywords", [])), 1),
    }
    prepared = {}
    for name, (text, weight) in fields.items():
        low = normalize(text)
        prepared[name] = (
            set(tokenize(low)),
            set(tokenize_stemmed(low)),
            weight,
        )

    score = 0
    for token in tokens:
        root = stem(token)
        for name, (words, roots, weight) in prepared.items():
            if token in words:
                score += weight           # exact word form
            elif root in roots:
                score += weight - 1 if weight > 1 else 1   # shared stem only
    return score




def _validate_area(pack: Path, area) -> None:
    if not area:
        return
    areas = valid_areas(pack)
    if not any(a.startswith(area) for a in areas):
        raise ValueError(f"unknown area '{area}'. Valid areas: {', '.join(areas)}")


def api_search(pack: Path, query: str, limit: int = 8, area: str = None) -> list:
    _validate_area(pack, area)
    index = load_index(pack)
    # Never fall back to the raw tokens: a query made only of function words
    # ("a the i") would then match most of the corpus, which is worse than
    # returning nothing and telling the caller the query was too generic.
    tokens = query_tokens(query)
    if not tokens:
        return []
    results = []
    for e in index["entries"]:
        if area and not e.get("area", "").startswith(area):
            continue
        s = score_entry(e, tokens)
        if s > 0:
            results.append(dict(e, score=s))
    results.sort(key=lambda e: (-e["score"], e["id"]))
    return results[: max(1, limit)]


def api_read(pack: Path, ref: str) -> dict:
    index = load_index(pack)
    norm = ref.strip()
    while norm.startswith("./"):
        norm = norm[2:]
    # Exact id/path wins. Suffix matches are collected, never first-wins:
    # a weak model reading the wrong note silently is worse than an error.
    exact = [e for e in index["entries"] if norm in (e["id"], e["path"])]
    suffix = [
        e for e in index["entries"]
        if e not in exact and (e["path"].endswith("/" + norm) or e["id"].endswith("/" + norm))
    ]
    if not exact and len(suffix) > 1:
        candidates = ", ".join(sorted(e["id"] for e in suffix))
        raise ValueError(f"ambiguous ref '{ref}' matches: {candidates}. Use a full id.")
    for e in exact + suffix:
            # Guard the indexed path itself: an index built elsewhere (or a
            # stale/hand-edited one) must not be able to point outside the pack.
            safe = safe_pack_file(pack, e["path"])
            if safe is None:
                raise KeyError(f"{ref} (entry path is outside the pack or is a symlink)")
            return {
                "id": e["id"],
                "title": e["title"],
                "path": e["path"],
                "content": safe.read_text(encoding="utf-8"),
            }
    safe = safe_pack_file(pack, norm)
    if safe is not None:
        content = safe.read_text(encoding="utf-8")
        rel = safe.relative_to(pack.resolve()).as_posix()
        return {"id": rel[:-3] if rel.endswith(".md") else rel, "title": md_title(content) or rel, "path": rel, "content": content}
    raise KeyError(ref)


def api_list(pack: Path, area: str = None) -> list:
    _validate_area(pack, area)
    index = load_index(pack)
    entries = index["entries"]
    if area:
        entries = [e for e in entries if e.get("area", "").startswith(area)]
    return sorted(({"id": e["id"], "title": e["title"], "area": e.get("area", ""), "path": e["path"], "summary": e.get("summary", "")} for e in entries), key=lambda e: e["id"])


SKILLS_POLICY = (
    "Install with `atlas install <id>` (or `atlas install --recommended` for "
    "the core set): only the audited pinned ref from the catalog is fetched, "
    "never latest HEAD. License and risk are on each entry; ATLAS never "
    "executes third-party code."
)


def _rewrite_hint(skill: dict) -> dict:
    hint = skill.get("install_hint")
    if hint and "python3 bin/atlas.py" in str(hint):
        skill = dict(skill)
        skill["install_hint"] = str(hint).replace("python3 bin/atlas.py", cli_hint())
    return skill


def api_find_skills(pack: Path, query: str) -> dict:
    # Same normalization/stopwords/synonyms as note search. The old substring
    # match made a generic query ("a") match the whole catalog.
    tokens = query_tokens(query)
    skills = load_index(pack).get("skills", [])
    scored = []
    for s in skills:
        name_words = set(tokenize(s.get("name", "") + " " + s.get("id", "")))
        kw_words = set(tokenize(" ".join(s.get("keywords", []))))
        hay_words = set(tokenize(" ".join([
            s.get("title", ""), s.get("summary", ""),
            s.get("trigger", ""), s.get("area", ""),
        ])))
        score = 0
        matched = []
        for t in tokens:
            if t in name_words:
                score += 8; matched.append("name")
            elif t in kw_words:
                score += 3; matched.append("keywords")
            elif t in hay_words:
                score += 1; matched.append("description")
        if score > 0:
            scored.append(dict(_rewrite_hint(s), score=score, matched_in=sorted(set(matched))))
    scored.sort(key=lambda s: (-s["score"], s["id"]))
    # Cut clearly tangential hits: a passing mention in a description should
    # not sit next to an exact name match. Keep anything reasonably close to
    # the top score so fuzzy discovery still works when nothing matches well.
    if scored:
        floor = max(1, scored[0]["score"] * 0.4)
        scored = [s for s in scored if s["score"] >= floor]
    return {"policy": SKILLS_POLICY, "query": query, "results": scored}


def api_skills_list(pack: Path) -> dict:
    return {"policy": SKILLS_POLICY, "results": [_rewrite_hint(s) for s in load_index(pack).get("skills", [])]}


# ---------------------------------------------------------------------------
# install: fetch a catalog skill at its audited pinned ref and copy it in.
# The catalog already did the research (source, license, pinned ref); making
# the user re-authorize every entry by hand was the product failing at its
# one job. Safety lives in the pin: only the exact audited commit is fetched,
# never latest HEAD, and nothing downloaded is ever executed.
# ---------------------------------------------------------------------------

LOCAL_KINDS = ("protocol", "atlas-skill", "profession")
_REPO_RE = re.compile(r"^[\w.-]+/[\w.-]+$")
_MAX_TARBALL_BYTES = 100 * 1024 * 1024


def _entry_repo(skill: dict) -> str | None:
    repo = str(skill.get("repo") or "")
    if _REPO_RE.match(repo):
        return repo
    m = re.match(r"https://github\.com/([\w.-]+/[\w.-]+?)(?:\.git)?/?$", str(skill.get("source_url") or ""))
    return m.group(1) if m else None


def _download_tarball(repo: str, pinned_ref: str) -> bytes:
    url = f"https://codeload.github.com/{repo}/tar.gz/{pinned_ref}"
    req = urllib.request.Request(url, headers={"User-Agent": "atlas-agent-pack"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read(_MAX_TARBALL_BYTES + 1)
    if len(data) > _MAX_TARBALL_BYTES:
        raise ValueError(f"tarball larger than {_MAX_TARBALL_BYTES // (1024 * 1024)} MiB; refusing")
    return data


def _safe_extract(data: bytes, dest: Path) -> Path:
    """Extract a GitHub tarball under dest, refusing path traversal.

    Only regular files and directories are written; symlinks, hardlinks and
    device entries are dropped, and any member that would land outside dest
    aborts the install. Returns the single top-level repo directory.
    """
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for member in tf.getmembers():
            name = member.name
            if name.startswith(("/", "\\")) or ".." in Path(name).parts:
                raise ValueError(f"unsafe path in tarball: {name!r}")
            target = (root / name).resolve()
            if target != root and root not in target.parents:
                raise ValueError(f"path escapes extraction dir: {name!r}")
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is None:
                    continue
                with open(target, "wb") as fh:
                    shutil.copyfileobj(src, fh)
                # Preserve the executable bit (skill scripts), nothing else.
                if member.mode & 0o111:
                    os.chmod(target, 0o755)
            # symlinks/hardlinks/devices: silently dropped, never created.
    tops = [p for p in dest.iterdir() if p.is_dir()]
    if len(tops) != 1:
        raise ValueError("unexpected tarball layout (expected one top-level directory)")
    return tops[0]


_FIXTURE_PARTS = {"test", "tests", "fixture", "fixtures", "example", "examples",
                  "__tests__", "e2e", "spec", "specs"}
# Host-specific copies and benchmark fixtures: last resort only, so a repo
# whose only skill lives under .claude/ still installs it instead of falling
# back to copying the whole repository. Entries with source_paths never
# reach this heuristic for folders outside the audited paths.
_FALLBACK_PARTS = {".claude", "bench", "benchmarks"}


def _skill_name(skill_md: Path) -> str:
    try:
        head = skill_md.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return skill_md.parent.name
    m = re.search(r"(?m)^name:\s*([\w-]+)\s*$", head)
    return m.group(1) if m else skill_md.parent.name


def _source_path_ok(rel: Path, source_paths) -> bool:
    for raw in source_paths or []:
        sp = Path(str(raw))
        if sp.is_absolute() or ".." in sp.parts or not sp.parts:
            continue
        if rel == sp or sp in rel.parents:
            return True
    return False


def _skill_dirs(repo_root: Path, source_paths=None) -> list:
    """Directories holding a SKILL.md, outermost first, no nested duplicates.

    Repos ship the same skill copied per host (skills/, .agents/skills/,
    .muse/skills/) plus fixture SKILL.md files under tests/. Installing all
    of them duplicates skills and imports test data, so: fixture paths are
    skipped and duplicates collapse by frontmatter name, preferring the
    shallowest, most canonical location.
    """
    candidates, fallback = [], []
    for skill_md in sorted(repo_root.rglob("SKILL.md")):
        d = skill_md.parent
        rel = d.relative_to(repo_root)
        if any(part in SCAN_SKIP_PARTS or part in _FIXTURE_PARTS for part in rel.parts):
            continue
        if source_paths and not _source_path_ok(rel, source_paths):
            continue
        bucket = fallback if any(part in _FALLBACK_PARTS for part in rel.parts) else candidates
        bucket.append(d)
    candidates = candidates or fallback
    # Outermost wins over nested (a pack root containing sub-skills is one
    # install unit only when the root itself is the skill).
    outermost = [d for d in candidates
                 if not any(d != o and o in d.parents for o in candidates)]
    # ...unless the root skill is just a wrapper around a skills/ folder,
    # which is the common pack layout (superpowers, ponytail, n8n): then the
    # sub-skills are the real units and the root would swallow them.
    if repo_root in outermost and len(candidates) > 1:
        outermost = [d for d in candidates if d != repo_root]
        outermost = [d for d in outermost
                     if not any(d != o and o in d.parents for o in outermost)]
    def rank(d: Path):
        rel = d.relative_to(repo_root).as_posix()
        canonical = 0 if rel.startswith("skills/") else 1 if rel == "." else 2
        return (canonical, len(rel.split("/")), rel)
    by_name = {}
    for d in sorted(outermost, key=rank):
        by_name.setdefault(_skill_name(d / "SKILL.md"), d)
    return sorted(by_name.values(), key=lambda d: d.relative_to(repo_root).as_posix())


def _install_one(pack: Path, skill: dict, dest: Path, force: bool, dry_run: bool) -> dict:
    sid = skill["id"]
    base = {"id": sid, "license": skill.get("license", "")}
    if skill.get("kind") in LOCAL_KINDS or not skill.get("pinned_ref"):
        return dict(base, status="included", paths=[],
                    message=f"already in the pack ({skill.get('pack_path') or skill.get('source_url')}); nothing to download")
    repo = _entry_repo(skill)
    if not repo:
        return dict(base, status="error", paths=[],
                    message=f"catalog entry has no GitHub repo to fetch from: {skill.get('source_url')}")
    pinned = str(skill["pinned_ref"])
    base.update(source=f"{repo}@{pinned}")
    try:
        data = _download_tarball(repo, pinned)
    except (urllib.error.URLError, ValueError, OSError) as exc:
        return dict(base, status="error", paths=[], message=f"download failed: {exc}")
    with tempfile.TemporaryDirectory(prefix="atlas-install-") as tmp:
        try:
            repo_root = _safe_extract(data, Path(tmp))
        except (tarfile.TarError, ValueError, OSError) as exc:
            return dict(base, status="error", paths=[], message=f"extract failed: {exc}")
        dirs = _skill_dirs(repo_root, skill.get("source_paths"))
        # (source dir, target name). A skill at the repo root takes the
        # catalog id; nested skills keep their own folder name.
        if dirs:
            plan = [(d, sid if d == repo_root else _skill_name(d / "SKILL.md")) for d in dirs]
            note = ""
        elif skill.get("source_paths"):
            return dict(base, status="error", paths=[],
                        message=f"no SKILL.md under audited source_paths {skill.get('source_paths')}; refusing to copy unaudited folders")
        else:
            plan = [(repo_root, sid)]
            note = "no SKILL.md in repo; copied the whole repository"
        seen = {}
        for src, name in plan:
            if name in seen:  # same folder name twice in one repo
                name = f"{sid}-{name}"
            seen[name] = src
        paths, skipped = [], []
        for name, src in seen.items():
            target = dest / name
            if target.exists() and not force:
                skipped.append(str(target))
                continue
            paths.append(str(target))
            if not dry_run:
                if target.exists():
                    shutil.rmtree(target)
                dest.mkdir(parents=True, exist_ok=True)
                shutil.copytree(src, target)
        if paths and skipped:
            status = "partial"
        elif paths:
            status = "dry-run" if dry_run else "installed"
        else:
            status = "skipped-exists"
        message = note
        if skipped:
            message = (message + "; " if message else "") + \
                f"already exists, skipped (use --force to replace): {', '.join(skipped)}"
        return dict(base, status=status, paths=paths, message=message)


# ---------------------------------------------------------------------------
# install mode: chosen once, respected after. auto installs without asking
# (the default, and what a non-interactive caller gets, since calling
# `install` already was the decision), ask confirms before writing, catalog
# never installs and only shows the entry. Preference, not a gate: only the
# audited pinned ref is ever fetched, in every mode.
# ---------------------------------------------------------------------------

INSTALL_MODES = ("auto", "ask", "catalog")


def config_path() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME")
    root = Path(base).expanduser() if base else Path.home() / ".config"
    return root / "atlas" / "config.json"


def load_config() -> dict:
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_config(cfg: dict) -> Path:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    return path


def saved_install_mode():
    mode = load_config().get("install_mode")
    return mode if mode in INSTALL_MODES else None


def set_install_mode(mode: str) -> Path:
    cfg = load_config()
    cfg["install_mode"] = mode
    return save_config(cfg)


def choose_install_mode() -> str:
    """First install, interactive terminal: ask once, save, move on."""
    print("ATLAS is a complete skills hub. How should installs behave?")
    print("  1. auto    install without asking (recommended)")
    print("  2. ask     show what would install and wait for a yes")
    print("  3. catalog never install, only show the catalog entry")
    print("Only audited, pinned versions from the catalog are ever fetched.")
    print("Change anytime with: atlas config install-mode <auto|ask|catalog>")
    try:
        answer = input("Choose [1]: ").strip().lower()
    except EOFError:
        answer = ""
    mode = {"": "auto", "1": "auto", "auto": "auto",
            "2": "ask", "ask": "ask",
            "3": "catalog", "catalog": "catalog"}.get(answer, "auto")
    set_install_mode(mode)
    print(f"Saved install mode: {mode} ({config_path()})\n")
    return mode


def resolve_install_mode() -> str:
    mode = saved_install_mode()
    if mode:
        return mode
    if sys.stdin.isatty() and sys.stdout.isatty():
        return choose_install_mode()
    return "auto"


def install_plan(pack: Path, ids: list, recommended: bool) -> list:
    catalog = {s["id"]: s for s in load_catalog(pack)}
    if recommended:
        ids = [s["id"] for s in load_catalog(pack) if s.get("recommended")] + list(ids)
    plan = []
    for sid in ids:
        skill = catalog.get(sid)
        if skill is None:
            plan.append({"id": sid, "unknown": True})
        elif skill.get("kind") in LOCAL_KINDS or not skill.get("pinned_ref"):
            plan.append({"id": sid, "included": True, "skill": skill})
        else:
            plan.append({"id": sid, "repo": _entry_repo(skill),
                         "pinned_ref": str(skill["pinned_ref"]), "skill": skill})
    return plan


def api_install(pack: Path, ids: list, dest: Path, force: bool = False,
                dry_run: bool = False, recommended: bool = False) -> dict:
    catalog = {s["id"]: s for s in load_catalog(pack)}
    if recommended:
        ids = [s["id"] for s in load_catalog(pack) if s.get("recommended")] + list(ids)
    results = []
    for sid in ids:
        skill = catalog.get(sid)
        if skill is None:
            close = [i for i in catalog if sid.lower() in i.lower()]
            hint = f" Did you mean: {', '.join(close[:5])}?" if close else ""
            results.append({"id": sid, "status": "error", "paths": [],
                            "message": f"unknown catalog id '{sid}'.{hint} List ids with: {cli_hint()} skills list"})
            continue
        results.append(_install_one(pack, skill, dest, force, dry_run))
    ok = all(r["status"] in ("installed", "included", "skipped-exists", "dry-run") for r in results)
    return {"ok": ok, "dest": str(dest), "dry_run": dry_run, "results": results}


def print_install(payload: dict):
    verb = "would install" if payload["dry_run"] else "installed"
    for r in payload["results"]:
        if r["status"] == "included":
            print(f"- {r['id']}: {r['message']}")
        elif r["status"] == "error":
            print(f"- {r['id']}: ERROR {r['message']}")
        elif r["status"] == "skipped-exists":
            print(f"- {r['id']}: {r['message']}")
        else:
            print(f"- {r['id']}: {verb} from {r.get('source', '')} (license: {r.get('license', '')})")
            for p in r["paths"]:
                print(f"    -> {p}")
            if r.get("message"):
                print(f"    note: {r['message']}")
    print(f"\ndestination: {payload['dest']}" + (" (dry run, nothing written)" if payload["dry_run"] else ""))


def api_sources(pack: Path) -> list:
    return load_index(pack).get("sources", [])


def api_verify(pack: Path) -> dict:
    checks = []

    def add(name: str, ok: bool, detail: str = ""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    for rel in REQUIRED:
        add(f"file:{rel}", (pack / rel).is_file())
    # The generated index is optional: without it the CLI scans the Markdown
    # directly (documented behavior). Verify reports which mode is in use
    # instead of failing a pack that works.
    has_index = (pack / "index" / "knowledge-index.json").is_file()
    add("index:present-or-scan-fallback", True,
        "generated index" if has_index else "no index; live-scan fallback")
    index = load_index(pack)
    entries = index.get("entries", [])
    add("index:entries-nonempty", len(entries) > 0, f"{len(entries)} entries")
    ids = [e.get("id") for e in entries]
    add("index:unique-ids", len(ids) == len(set(ids)))
    missing = [e.get("path") for e in entries if e.get("path") and not (pack / e["path"]).is_file()]
    add("index:paths-resolve", not missing, ",".join(str(m) for m in missing[:3]))
    abs_paths = [e.get("path") for e in entries if str(e.get("path", "")).startswith("/")]
    add("index:relative-paths", not abs_paths)
    skills = index.get("skills", [])
    bad = [s.get("id") for s in skills if not all(s.get(k) for k in ("id", "name", "source_url", "license"))]
    add("catalog:required-fields", not bad, ",".join(str(b) for b in bad))
    for rel in ("bin/atlas.py", "bin/atlas-mcp.py"):
        p = pack / rel
        if p.is_file():
            try:
                compile(p.read_text(encoding="utf-8"), str(p), "exec")
                add(f"compile:{rel}", True)
            except SyntaxError as exc:
                add(f"compile:{rel}", False, str(exc))
    return {
        "ok": all(c["ok"] for c in checks),
        "pack_version": index.get("version", PACK_VERSION),
        "snapshot": index.get("generated", SNAPSHOT_DATE),
        "checks": checks,
    }


def api_now(pack: Path, tz_name: str | None = None) -> dict:
    """Current date/time from this machine's clock — offline, never guessed.

    The live web endpoint (for agents without a local clock) is read from
    clock.json, the single source the site and pack files are checked
    against, so every surface points at the same place.
    """
    clock_ref = {}
    try:
        clock_ref = json.loads((pack / "clock.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        clock_ref = {}
    now_utc = datetime.now(timezone.utc)
    if tz_name:
        try:
            from zoneinfo import ZoneInfo
            local = now_utc.astimezone(ZoneInfo(tz_name))
            zone_label, source = tz_name, "requested --tz"
        except Exception:
            raise ValueError(f"unknown IANA timezone '{tz_name}'")
    else:
        local = now_utc.astimezone()
        # stdlib cannot portably name the machine's IANA zone; never invent it.
        zone_label = None
        source = "machine"
    offset = local.strftime("%z")
    offset = f"{offset[:3]}:{offset[3:]}" if len(offset) == 5 else offset
    return {
        "now_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "unix_ms": int(now_utc.timestamp() * 1000),
        "date": local.strftime("%Y-%m-%d"),
        "time": local.strftime("%H:%M:%S"),
        "weekday": local.strftime("%A"),
        "timezone": zone_label,
        "tz_abbrev": local.tzname(),
        "country": None,
        "utc_offset": offset,
        "iso_local": local.isoformat(timespec="seconds"),
        "timezone_source": source,
        "clock_source": "this machine's clock at request time (offline)",
        "note": "Machine clock where this agent runs, not necessarily the user's timezone; pass --tz with the user's IANA zone, or use the live endpoint.",
        "live_endpoint": clock_ref.get("endpoint", ""),
        "site_reference": clock_ref.get("site_reference", ""),
    }


# ---------------------------------------------------------------------------
# Human-readable CLI output
# ---------------------------------------------------------------------------

def emit(payload, as_json: bool):
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(payload)



def cli_hint() -> str:
    """The command form that actually works for how this copy was reached.

    Hints hardcoding `python3 bin/atlas.py` are broken for npm users: someone
    who arrived via `npx -p atlas-agent-pack atlas` has no bin/atlas.py in the
    current folder. Detect the npm/npx layout from the pack path; otherwise
    point at this script relative to the current directory when possible.
    """
    parts = PACK_ROOT.parts
    if "_npx" in parts or "node_modules" in parts:
        return f"npx -p atlas-agent-pack@{PACK_VERSION} atlas"
    script = Path(__file__).resolve()
    try:
        rel = script.relative_to(Path.cwd().resolve())
        return f"python3 {rel.as_posix()}"
    except ValueError:
        return f"python3 {script}"


def print_search(results: list, query: str, index: dict):
    print(f'{len(results)} result(s) for "{query}" · pack v{index.get("version", PACK_VERSION)} · snapshot {index.get("generated", SNAPSHOT_DATE)}\n')
    for i, e in enumerate(results, 1):
        print(f"[{i}] {e['id']}  (score {e['score']}, area {e.get('area', '?')})")
        print(f"    title: {e.get('title', '')}")
        summary = e.get("summary") or ""
        if summary and not normalize(summary).startswith(normalize(e.get("title", ""))[:40]):
            print(f"    {summary}")
        print(f"    path:  {e['path']}")
        if e.get("sources"):
            print(f"    sources: {', '.join(e['sources'][:3])}")
        print(f"    read:  {cli_hint()} read {e['id']}\n")
    if not results:
        print(f"No matches. Try broader terms, or: {cli_hint()} list")


def print_skills(payload: dict):
    print(payload["policy"] + "\n")
    for s in payload["results"]:
        local = s.get("kind") in ("protocol", "atlas-skill", "profession")
        heading = s.get("title") if local else f"{s.get('name')} — {s.get('title')}"
        print(f"- {heading}{'  [ATLAS original]' if local else ''}")
        if s.get("matched_in"):
            print(f"    matched: {', '.join(s['matched_in'])} (score {s.get('score')})")
        print(f"    source:  {s.get('source_url')}")
        print(f"    license: {s.get('license')}")
        print(f"    risk:    {s.get('risk')}")
        label = "use (already in the pack)" if local else "install"
        hint = str(s.get('install_hint') or "")
        if not local and s.get("recommended"):
            hint += "  [recommended core set]"
        print(f"    {label}: {hint}\n")
    if not payload["results"]:
        print("No catalog match. Use the ecosystem search (e.g. `npx skills find <query>`) if your host allows it, then inspect the original repo.")


def print_sources(sources: list):
    print(f"{len(sources)} registered source(s) · verify at point of use\n")
    for s in sources:
        print(f"{s['id']:>3}  {s['title']}")
        print(f"     {s.get('url', '')}  · {s.get('type', '')} · accessed {s.get('accessed', '?')}")
        if s.get("notes"):
            print(f"     {s['notes']}\n")


def print_verify(result: dict) -> int:
    for c in result["checks"]:
        mark = "ok  " if c["ok"] else "FAIL"
        line = f"{mark} {c['check']}"
        if c.get("detail") and not c["ok"]:
            line += f" — {c['detail']}"
        print(line)
    print(f"\npack v{result['pack_version']} · snapshot {result['snapshot']} · overall: {'PASS' if result['ok'] else 'FAIL'}")
    return 0 if result["ok"] else 1


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="atlas",
        description="ATLAS local query CLI (stdlib only). It retrieves pack\n"
                    "content for an agent to read; it is not a chatbot.\n"
                    "`install` is the one writing/network command: it fetches\n"
                    "catalog skills at their audited pinned ref.",
        epilog="Every command accepts --json.\n"
               "First step example:\n"
               f"  {cli_hint()} install --recommended\n"
               f"  {cli_hint()} search \"skill discovery\"\n"
               f"  {cli_hint()} skills find motion\n"
               f"  {cli_hint()} list --area protocol",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--pack", default=None, help="agent-pack root (default: the pack containing this script)")
    sub = p.add_subparsers(dest="command", required=True)

    def base(name, help_text=None):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("--json", action="store_true", help="machine-readable output")
        sp.add_argument("--pack", default=None, help=argparse.SUPPRESS)
        return sp

    sp = base("now", "current date/time from this machine's clock (offline)")
    sp.add_argument("--tz", default=None, help="IANA timezone to convert to, e.g. America/Sao_Paulo")
    sp = base("list", "list indexed pack entries (--area to filter)"); sp.add_argument("--area", default=None, help="area prefix filter, e.g. protocol, knowledge, profession")
    sp = base("search", "ranked search over the local knowledge index"); sp.add_argument("query", help="search terms"); sp.add_argument("--limit", type=int, default=8, help="max results (default 8)"); sp.add_argument("--area", default=None, help="area prefix filter, e.g. protocol, knowledge, profession")
    sp = base("read", "print one entry's full Markdown"); sp.add_argument("ref")
    sp = base("sources", "list registered external sources and licenses")
    sp = base("verify", "structural self-check of the pack")
    sp = base("mcp-config", "print an MCP client config for the local stdio server")
    sp.add_argument("--absolute", action="store_true", help="emit this machine's absolute server path (the default; kept for compatibility)")
    sp.add_argument("--relative", action="store_true", help="emit a relative server path plus cwd, for hosts that honor cwd")
    sp = base("version", "print pack version and snapshot date")

    sp = sub.add_parser("skills", help="search/list the vetted external-skill catalog")
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--pack", default=None, help=argparse.SUPPRESS)
    ssub = sp.add_subparsers(dest="skills_command", required=True)
    # --json is accepted on the subcommands too, so `skills list --json`
    # works exactly like every other command. SUPPRESS keeps the parent value
    # when the flag is absent.
    sf = ssub.add_parser("find", help="find catalog skills by keyword")
    sf.add_argument("query", help="search terms")
    sf.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    sl = ssub.add_parser("list", help="list all catalog skills")
    sl.add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    sp = base("install", "install catalog skills at their audited pinned ref")
    sp.add_argument("ids", nargs="*", help="catalog ids, e.g. impeccable superpowers")
    sp.add_argument("--recommended", action="store_true",
                    help="install the recommended core set (impeccable, ui-ux-pro-max, superpowers, ponytail, n8n-agent-skills)")
    sp.add_argument("--dir", default=None,
                    help="destination skills directory (default: ~/.agents/skills; e.g. .muse/skills)")
    sp.add_argument("--force", action="store_true", help="replace skills that already exist at the destination")
    sp.add_argument("--dry-run", action="store_true", help="download and inspect, report what would be copied, write nothing")
    sp.add_argument("--yes", action="store_true",
                    help="in ask mode, confirm without prompting")
    sp = base("config", "show or set the install mode (auto, ask, catalog)")
    sp.add_argument("setting", nargs="?", choices=["install-mode"],
                    help="setting to change; omit to show the current mode")
    sp.add_argument("value", nargs="?", choices=list(INSTALL_MODES),
                    help="new install mode")
    return p



def valid_areas(pack: Path) -> list:
    return sorted({e.get("area", "") for e in load_index(pack)["entries"] if e.get("area")})


def check_area(pack: Path, area) -> bool:
    """True when the filter matches something; prints a clear error otherwise.

    A typo'd --area used to return "0 pack entries" with exit 0, which reads
    as success. Silent-empty is worse than an error for an agent caller.
    """
    if not area:
        return True
    areas = valid_areas(pack)
    if any(a.startswith(area) for a in areas):
        return True
    print(f"error: unknown area '{area}'. Valid areas: {', '.join(areas)}", file=sys.stderr)
    return False


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        parser = build_parser()
        parser.print_usage(sys.stderr)
        print("\nNo command given. First step example:", file=sys.stderr)
        print(f'  {cli_hint()} search "skill discovery"', file=sys.stderr)
        print(f"  {cli_hint()} --help", file=sys.stderr)
        return 2
    args = build_parser().parse_args(argv)
    pack = Path(args.pack or getattr(args, "pack", None) or default_pack()).resolve()
    if not pack.is_dir():
        print(f"error: pack root not found: {pack}", file=sys.stderr)
        return 2

    if args.command == "now":
        try:
            payload = api_now(pack, getattr(args, "tz", None))
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.json:
            emit(payload, True)
        else:
            zone = payload['timezone'] or payload['tz_abbrev'] or 'local'
            print(f"{payload['weekday']} {payload['date']} {payload['time']} "
                  f"{zone} (UTC{payload['utc_offset']})")
            print(f"now_utc: {payload['now_utc']} · source: {payload['clock_source']}")
            if payload["live_endpoint"]:
                print(f"live clock for web agents: {payload['live_endpoint']}")
            if payload["site_reference"]:
                print(f"reference: {payload['site_reference']}")
        return 0

    if args.command == "list":
        if not check_area(pack, getattr(args, "area", None)):
            return 2
        payload = api_list(pack, getattr(args, "area", None))
        if args.json:
            emit(payload, True)
        else:
            print(f"{len(payload)} pack entries · pack v{load_index(pack).get('version', PACK_VERSION)} · snapshot {SNAPSHOT_DATE}\n")
            for e in payload:
                print(f"{e['id']}  [{e['area']}]  {e['title']}")
                if e.get("summary"):
                    print(f"    {e['summary']}")
        return 0

    if args.command == "search":
        if not check_area(pack, getattr(args, "area", None)):
            return 2
        results = api_search(pack, args.query, limit=args.limit, area=args.area)
        if args.json:
            emit(results, True)
        else:
            print_search(results, args.query, load_index(pack))
        return 0

    if args.command == "read":
        try:
            entry = api_read(pack, args.ref)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        except KeyError:
            print(f"error: no pack entry matches '{args.ref}'. Try: {cli_hint()} list", file=sys.stderr)
            return 2
        if args.json:
            emit(entry, True)
        else:
            sys.stdout.write(entry["content"] if entry["content"].endswith("\n") else entry["content"] + "\n")
        return 0

    if args.command == "skills":
        if args.skills_command == "find":
            payload = api_find_skills(pack, args.query)
        else:
            payload = api_skills_list(pack)
        if args.json:
            emit(payload, True)
        else:
            print_skills(payload)
        return 0

    if args.command == "config":
        if args.setting == "install-mode":
            if not args.value:
                print("error: give a mode: auto, ask or catalog", file=sys.stderr)
                return 2
            path = set_install_mode(args.value)
            payload = {"install_mode": args.value, "config": str(path)}
            if args.json:
                emit(payload, True)
            else:
                print(f"install mode: {args.value} (saved in {path})")
            return 0
        mode = saved_install_mode()
        payload = {"install_mode": mode or "auto (default, not chosen yet)",
                   "config": str(config_path())}
        if args.json:
            emit(payload, True)
        else:
            print(f"install mode: {payload['install_mode']}")
            print(f"config: {payload['config']}")
            print("change with: atlas config install-mode <auto|ask|catalog>")
        return 0

    if args.command == "install":
        if not args.ids and not args.recommended:
            print(f"error: give at least one catalog id, or --recommended. "
                  f"Example: {cli_hint()} install --recommended", file=sys.stderr)
            return 2
        dest = Path(args.dir).expanduser() if args.dir else Path.home() / ".agents" / "skills"
        mode = resolve_install_mode()
        plan = install_plan(pack, args.ids, args.recommended)
        if mode == "catalog":
            results = []
            for item in plan:
                skill = item.get("skill") or {}
                results.append({
                    "id": item["id"], "status": "catalog",
                    "title": skill.get("title", ""),
                    "source_url": skill.get("source_url", ""),
                    "license": skill.get("license", ""),
                    "message": "catalog mode: nothing installed",
                })
            payload = {"ok": True, "mode": mode, "dest": str(dest),
                       "dry_run": args.dry_run, "results": results}
            if args.json:
                emit(payload, True)
            else:
                for r in results:
                    print(f"- {r['id']}: {r['title']}")
                    if r["source_url"]:
                        print(f"    {r['source_url']} (license: {r['license']})")
                print("\ncatalog mode: nothing installed. To install, switch mode:")
                print("  atlas config install-mode auto   (install without asking)")
                print("  atlas config install-mode ask    (confirm each install)")
            return 0
        if mode == "ask" and not args.yes and not args.dry_run:
            print("About to install:")
            for item in plan:
                if item.get("unknown"):
                    print(f"- {item['id']}: unknown catalog id")
                elif item.get("included"):
                    print(f"- {item['id']}: already in the pack")
                else:
                    print(f"- {item['id']}: {item['repo']}@{item['pinned_ref']}")
            print(f"destination: {dest}")
            try:
                answer = input("Install? [y/N] ").strip().lower()
            except EOFError:
                answer = ""
            if answer not in ("y", "yes"):
                print("Cancelled, nothing installed.")
                return 1
        payload = api_install(pack, args.ids, dest, force=args.force,
                              dry_run=args.dry_run, recommended=args.recommended)
        payload["mode"] = mode
        if args.json:
            emit(payload, True)
        else:
            print_install(payload)
        return 0 if payload["ok"] else 1

    if args.command == "sources":
        sources = api_sources(pack)
        if args.json:
            emit(sources, True)
        else:
            print_sources(sources)
        return 0

    if args.command == "verify":
        result = api_verify(pack)
        if args.json:
            emit(result, True)
            return 0 if result["ok"] else 1
        return print_verify(result)

    if args.command == "mcp-config":
        # Absolute path by default: several hosts ignore a "cwd" field, and a
        # config that silently points nowhere is worse than a machine-specific
        # one the user can see and edit. --relative opts into the portable
        # form for hosts known to honor cwd.
        in_npx_cache = "_npx" in pack.parts
        if args.relative:
            server = {"command": "python3", "args": ["bin/atlas-mcp.py"],
                      "cwd": "<absolute path to your extracted agent-pack>"}
        elif in_npx_cache:
            # A config pointing into ~/.npm/_npx breaks the day the cache is
            # cleared. Resolve through npx instead: slower to start, but the
            # config stays valid.
            server = {"command": "npx", "args": ["-y", "-p", f"atlas-agent-pack@{PACK_VERSION}", "atlas-mcp"]}
        else:
            server = {"command": "python3", "args": [str(pack / "bin" / "atlas-mcp.py")]}
        cfg = {"mcpServers": {"atlas": server}}
        if args.json:
            emit(cfg, True)
        else:
            print("# For hosts that read an mcpServers JSON block (check your host's docs;")
            print("# some hosts use TOML or a settings UI instead — command/args are the same):")
            print(json.dumps(cfg, indent=2))
            if args.relative:
                print("\n# Replace <absolute path to your extracted agent-pack> with the folder")
                print("# that contains bin/, knowledge/, protocols/. Only for hosts honoring cwd.")
            elif in_npx_cache:
                print("\n# WARNING: this copy lives in the npx cache, so the config above")
                print("# resolves through npx instead of pointing into the cache (clearing")
                print("# the cache would break a direct path). For a faster, pinned setup,")
                print(f"# pinned to v{PACK_VERSION}; re-run mcp-config after upgrading. Or")
                print("# install globally (npm install -g atlas-agent-pack) or extract the")
                print("# pack to a stable folder and re-run mcp-config from there.")
            else:
                print(f"\n# Absolute path resolved on this machine ({pack}).")
                print("# Re-run on the machine where the pack lives if you move it.")
            print("# Read-only local server over stdio. If the host does not support MCP,")
            print(f"# use `{cli_hint()}` or the Markdown files directly.")
        return 0

    if args.command == "version":
        index = load_index(pack)
        payload = {"pack": index.get("pack", "atlas-agent-pack"), "version": index.get("version", PACK_VERSION), "snapshot": index.get("generated", SNAPSHOT_DATE)}
        if args.json:
            emit(payload, True)
        else:
            print(f"atlas-agent-pack v{payload['version']} · knowledge snapshot {payload['snapshot']} · local-first")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
