#!/usr/bin/env python3
"""Static checks for index.html: accessibility, contrast, links, catalog sync.

Deliberately dependency-free and static: no browser, no network. It catches
structural regressions (missing landmarks, unlabeled inputs, low-contrast
tokens, broken local links) that used to go unnoticed. It cannot replace a
real browser and screen-reader pass, and does not claim to.

Run: python3 scripts/check_site.py
"""
from __future__ import annotations

import html.parser
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
PACK = ROOT / "agent-pack"

failures: list[str] = []
notes: list[str] = []


def fail(message: str) -> None:
    failures.append(message)


def ok(message: str) -> None:
    notes.append(message)


# ---------------------------------------------------------------------------
# Parse
# ---------------------------------------------------------------------------

source = INDEX.read_text(encoding="utf-8")

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}


class StructureParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list = []
        self.mismatches: list = []
        self.headings: list = []
        self.ids: list = []
        self._heading: dict | None = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in VOID:
            return
        if re.fullmatch(r"h[1-6]", tag):
            self._heading = {"level": int(tag[1]), "text": ""}
        self.stack.append(tag)
        if "id" in attrs:
            self.ids.append(attrs["id"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if re.fullmatch(r"h[1-6]", tag) and self._heading:
            self.headings.append(self._heading)
            self._heading = None
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            # Record the first mismatch, then recover to keep parsing.
            while self.stack and self.stack[-1] != tag:
                self.mismatches.append(f"unclosed <{self.stack.pop()}> before </{tag}>")
            if self.stack:
                self.stack.pop()
        else:
            self.mismatches.append(f"stray </{tag}>")

    def handle_data(self, data):
        if self._heading is not None and data.strip():
            self._heading["text"] += data.strip() + " "


parser = StructureParser()
parser.feed(source)

if parser.mismatches:
    fail(f"index.html: HTML nesting problems: {parser.mismatches[:3]}")
else:
    ok("HTML nesting is balanced")

if parser.stack:
    fail(f"index.html: unclosed tags at EOF: {parser.stack[:3]}")

dupes = {i for i in parser.ids if parser.ids.count(i) > 1}
if dupes:
    fail(f"index.html: duplicate ids: {sorted(dupes)}")

# ---------------------------------------------------------------------------
# Accessibility structure
# ---------------------------------------------------------------------------

def has(pattern: str) -> bool:
    return re.search(pattern, source, re.I | re.S) is not None


if not has(r"<main[\s>]"):
    fail("a11y: no <main> landmark — screen readers cannot jump to the content")
else:
    ok("<main> landmark present")

if not has(r'class="skip-link"|href="#main-content"'):
    fail("a11y: no skip link — keyboard users must tab through the whole header")
else:
    ok("skip link present")

if not re.search(r"<html[^>]+lang=", source, re.I):
    fail("a11y: <html> has no lang attribute")
else:
    ok("<html lang> present")

for m in re.finditer(r"<input\b[^>]*>", source, re.I):
    tag = m.group(0)
    input_id = re.search(r'id="([^"]+)"', tag)
    labelled = bool(re.search(r"aria-label(?:ledby)?=", tag))
    if input_id and re.search(rf'<label[^>]+for="{re.escape(input_id.group(1))}"', source, re.I):
        labelled = True
    if not labelled:
        fail(f"a11y: input without a label or aria-label: {tag[:80]}")

for m in re.finditer(r"<canvas\b[^>]*>", source, re.I):
    if not re.search(r'aria-hidden="true"', m.group(0)):
        fail("a11y: <canvas> is decorative but not aria-hidden, so it is announced as an empty region")
    else:
        ok("decorative canvas is aria-hidden")

previous = 0
for heading in parser.headings:
    level = heading["level"]
    if previous and level > previous + 1:
        fail(f"a11y: heading level jumps h{previous} -> h{level} at {heading['text'][:50]!r}")
    previous = level
if not failures or all("heading" not in f for f in failures):
    ok(f"heading hierarchy: {len(parser.headings)} headings, no skipped levels")

if re.search(r"<table", source, re.I) and not re.search(r"<caption", source, re.I):
    fail("a11y: <table> has no <caption>")
elif re.search(r"<table", source, re.I):
    ok("table has a caption")

if not has(r":focus-visible"):
    fail("a11y: no :focus-visible styles — keyboard focus is invisible on dark surfaces")
else:
    ok(":focus-visible styles present")

# Mobile nav: hiding the nav below a breakpoint with no replacement strands users.
mobile_nav = re.search(r"@media\s*\(max-width:\s*(\d+)px\)\s*\{[^}]*\.nav-links\s*\{[^}]*display:\s*none", source)
if mobile_nav:
    if not has(r'menu-toggle|nav-toggle|aria-expanded'):
        fail(f"a11y/responsive: nav is hidden below {mobile_nav.group(1)}px with no toggle replacement")
    else:
        ok("mobile nav has a toggle")

# Motion must never permanently hide content.
if has(r"\.motion-ready"):
    if not has(r"IntersectionObserver"):
        fail("motion: .motion-ready hides content but IntersectionObserver is absent")
    if "add(\"motion-ready\")" in source or "add('motion-ready')" in source:
        snippet = source[source.find("motion-ready\")"):
                         source.find("motion-ready\")") + 400] if "motion-ready\")" in source else ""
        if "IntersectionObserver" not in snippet and "'IntersectionObserver' in window" not in source:
            fail("motion: .motion-ready is applied without an IntersectionObserver feature check")

# Dead UI: a toast with no caller is a promise the product does not keep.
if re.search(r"function\s+showToast", source) and source.count("showToast") == 1:
    fail("dead code: showToast() is defined but never called")
if re.search(r'id="toast"', source) and not re.search(r"showToast\s*\(", source):
    fail("dead UI: #toast element exists with no code that shows it")

# ---------------------------------------------------------------------------
# Contrast (WCAG 2.1 ratio on the tokens actually used)
# ---------------------------------------------------------------------------

def luminance(hex_color: str) -> float:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def ratio(fg: str, bg: str) -> float:
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


tokens = {}
token_values = []  # every declared value, both themes
for name, value in re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{3,8})", source):
    tokens[name] = value  # last declaration wins, matching the cascade
    token_values.append(value)

TEXT_TOKENS = ["--text-primary", "--text-secondary", "--text-muted",
               "--accent-cyan", "--accent-emerald", "--accent-amber"]
SURFACES = ["--bg-canvas", "--bg-surface", "--bg-subtle", "--bg-elevated"]

if not tokens:
    fail("contrast: no color tokens found; check parse")
else:
    worst = []
    for text_token in TEXT_TOKENS:
        if text_token not in tokens:
            continue
        for surface_token in SURFACES:
            if surface_token not in tokens:
                continue
            r = ratio(tokens[text_token], tokens[surface_token])
            if r < 4.5:
                # --text-muted is used at small sizes across all surfaces.
                worst.append(f"{text_token} on {surface_token} = {r:.2f}:1")
    if worst:
        fail("contrast: these pairs fall below WCAG AA (4.5:1) for body text:\n    " + "\n    ".join(worst))
    else:
        ok(f"contrast: all {len(TEXT_TOKENS)} text tokens pass AA on {len(SURFACES)} surfaces")

# Hard-coded colours drift from the palette. Only colours that are NOT declared
# as a token (and are not pure black/white/transparent) are suspicious: they
# bypass theme switching and survive redesigns as invisible leftovers.
css_text = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", source, re.S))

def _hex_to_rgb(value: str):
    value = value.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{3,8}", value):
        return None
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) < 6:
        return None
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

declared = set()
for v in token_values:
    rgb = _hex_to_rgb(v)
    if rgb:
        declared.add(rgb)
# Every custom property whose value is an rgba() is a token too.
for name, value in re.findall(r"(--[a-z0-9-]+):\s*(rgba?\([^)]*\))", source):
    m = re.search(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", value)
    if m:
        declared.add(tuple(int(g) for g in m.groups()))

# A token's own RGB components are legitimate anywhere: rgba() is how the
# translucency variants are written, and color-mix()/shadows reuse them.
stray = set()
for r, g, b in re.findall(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", css_text):
    triple = (int(r), int(g), int(b))
    if triple in declared:
        continue
    if triple in ((0, 0, 0), (255, 255, 255)):
        continue  # pure black/white are legitimate in shadows and overlays
    stray.add(triple)
if stray:
    fail("palette: hard-coded colour(s) that bypass the token system: "
         + ", ".join(f"rgb{t}" for t in sorted(stray)))
else:
    ok(f"palette: every colour resolves to a declared token ({len(declared)} tokens)")

# ---------------------------------------------------------------------------
# Local links and catalog sync
# ---------------------------------------------------------------------------

broken = []
for href in sorted(set(re.findall(r'href="([^"#][^"]*)"', source))):
    if href.startswith(("http://", "https://", "mailto:", "data:")) or "${" in href:
        continue
    if not (ROOT / href.split("#")[0]).exists():
        broken.append(href)
if broken:
    fail(f"links: broken local hrefs: {broken}")
else:
    ok("links: every local href resolves")

external = sorted(set(re.findall(r'href="(https?://[^"]+)"', source)))
ok(f"links: {len(external)} external hrefs (not fetched here; HEAD-checked separately)")

# The catalog must not depend on JavaScript: the static cards are generated
# from the pack, and the script only re-renders the same data.
if "static:catalog:start" not in source:
    fail("catalog: no static (no-JS) catalog block — the section is empty without JavaScript")
else:
    static_block = source[source.find("static:catalog:start"):source.find("static:catalog:end")]
    cards = static_block.count('class="registry-card"')
    if cards == 0:
        fail("catalog: static catalog block contains no cards")
    else:
        ok(f"catalog: {cards} static cards render without JavaScript")

# Purpose: the page claims a live, offline search. If the demo is ever removed,
# or starts making network calls, that claim becomes false. Enforce both.
if re.search(r'id="skillSearch"', source):
    if "PACK_INDEX" not in source:
        fail("purpose: search input exists but no embedded index — the demo would be fake")
    elif "XMLHttpRequest" in source or any(
            m.group(1) not in ("'/api/now'", '"/api/now"')
            for m in re.finditer(r"fetch\(\s*('[^']*'|\"[^\"]*\")", source)):
        # Sole allowed call: the live-clock reference fetching its own
        # same-origin /api/now. Search itself stays fully embedded/offline.
        fail("purpose: the page makes network calls beyond /api/now, but claims to work offline")
    else:
        ok("purpose: search demo is live and fully embedded (only network call: /api/now clock)")
else:
    fail("purpose: the live search demo is gone; the page's central claim is now unbacked")

# No analytics, ever: the page promises zero telemetry.
if re.search(r"googletagmanager|gtag\(|sendBeacon|analytics\.js", source, re.I):
    fail("purpose: analytics detected, but the page claims no telemetry")
else:
    ok("purpose: no telemetry")

# License badge mapping, proven on the builder's own function: an entry whose
# license says NOT VERIFIED must render the warning class, a verified one must
# not. Checking it here keeps the rule testable when the catalog happens to
# contain no unverified entry — the rendered page can only agree with the data,
# and asserting "at least one badge" would be an assertion about the data.
try:
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_site  # noqa: E402

    flagged = build_site.site_entry({"id": "probe-flag", "kind": "skill", "license": "unknown — NOT VERIFIED"})
    plain = build_site.site_entry({"id": "probe-plain", "kind": "skill", "license": "MIT (LICENSE read 2026-12-17)"})
    if flagged["licenseBadge"] != "unverified" or plain["licenseBadge"] != "verified":
        fail("catalog: license badge mapping wrong "
             f"(NOT VERIFIED -> {flagged['licenseBadge']!r}, verified -> {plain['licenseBadge']!r})")
    else:
        ok("catalog: NOT VERIFIED licenses map to the warning badge")
except Exception as exc:  # noqa: BLE001
    fail(f"catalog: could not check license badge mapping: {exc}")

try:
    import subprocess
    build = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py"), "--check"],
                           capture_output=True, text=True, timeout=90)
    if build.returncode != 0:
        fail("catalog: index.html is out of date with the template or the pack\n" + build.stdout.strip())
    else:
        ok("catalog: index.html is current (template + pack catalog + search index)")
except Exception as exc:  # noqa: BLE001
    fail(f"catalog: could not run build check: {exc}")

# Catalog controls: text search, pressed state, counts and an announced
# result total. These regressed once as visual-only state; keep them honest.
catalog = json.loads((PACK / "catalog" / "skills.json").read_text(encoding="utf-8"))
if 'id="catalogSearch"' not in source:
    fail("catalog: no text search input for the catalog")
elif 'id="catalogStatus"' not in source or 'aria-live="polite"' not in source:
    fail("catalog: result count is not announced (aria-live status missing)")
else:
    ok("catalog: text search with announced result count")

filter_buttons = re.findall(r'<button class="tag-btn[^"]*"[^>]*data-cat="([^"]+)"[^>]*>([^<]+)</button>', source)
expected_counts = {"all": len(catalog["skills"])}
for skill in catalog["skills"]:
    expected_counts[skill["category"]] = expected_counts.get(skill["category"], 0) + 1
filter_problems = []
for category, label in filter_buttons:
    button = re.search(r'<button class="tag-btn[^"]*"[^>]*data-cat="' + category + r'"[^>]*>', source)
    if not button or "aria-pressed=" not in button.group(0):
        filter_problems.append(f"{category}: missing aria-pressed")
    count = re.search(r"\((\d+)\)", label)
    if not count or int(count.group(1)) != expected_counts.get(category):
        filter_problems.append(f"{category}: label count {label!r} != catalog {expected_counts.get(category)}")
if filter_problems:
    fail("catalog filters: " + "; ".join(filter_problems))
else:
    ok(f"catalog filters: aria-pressed and counts agree with the catalog ({len(filter_buttons)} buttons)")

# Credits rows for cataloged externals are generated from the same catalog
# as the cards. Assert agreement directly so the motion-license divergence
# (verified on the card, unverified in the credits) cannot come back.
if "static:credits:start" not in source:
    fail("credits: generated credits block is missing")
else:
    credits_block = source[source.find("static:credits:start"):source.find("static:credits:end")]
    credit_rows = re.findall(r"<tr>.*?</tr>", credits_block, re.S)
    missing = []
    for skill in catalog["skills"]:
        repo = skill.get("repo") or ""
        if not repo or repo == "ATLAS Agent Pack":
            continue
        # The license must sit in the same row as the skill, not merely
        # somewhere in the block ("MIT" alone would pass a wrong row).
        name = skill.get("name") or skill["id"]
        row = next((r for r in credit_rows
                    if f"<strong>{name}</strong>" in r), "")
        if not row or skill.get("license", "") not in row:
            missing.append(skill["id"])
    if missing:
        fail(f"credits: license text diverges from catalog for {missing}")
    else:
        ok("credits: every external license matches the catalog")

# Minimum label size: provenance metadata is the product, so it does not get
# set in 10px/11px type.
small_fonts = []
for value, unit in re.findall(r"font-size:\s*([0-9.]+)(rem|px)", css_text):
    px = float(value) * 16 if unit == "rem" else float(value)
    if px < 12:
        small_fonts.append(f"{value}{unit}")
if small_fonts:
    fail(f"a11y: font sizes below 12px remain: {sorted(set(small_fonts))}")
else:
    ok("a11y: no font size below 12px")

# SEO files and structured data must exist and agree with the pack version.
version = json.loads((PACK / "version.json").read_text(encoding="utf-8"))["version"]
robots = ROOT / "robots.txt"
sitemap = ROOT / "sitemap.xml"
if not robots.is_file() or "Sitemap:" not in robots.read_text(encoding="utf-8"):
    fail("seo: robots.txt missing or does not declare the sitemap")
elif not sitemap.is_file() or "atlas-lg.vercel.app/" not in sitemap.read_text(encoding="utf-8"):
    fail("seo: sitemap.xml missing or does not list the site")
elif "atlas-lg.vercel.app/privacy.html" not in sitemap.read_text(encoding="utf-8"):
    fail("seo: sitemap.xml does not list /privacy.html")
else:
    ok("seo: robots.txt and sitemap.xml present")
json_ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)
if not json_ld:
    fail("seo: no JSON-LD structured data")
else:
    try:
        structured = json.loads(json_ld.group(1))
        if structured.get("softwareVersion") != version:
            fail(f"seo: JSON-LD softwareVersion {structured.get('softwareVersion')!r} != pack {version!r}")
        else:
            ok("seo: JSON-LD version matches version.json")
    except json.JSONDecodeError as exc:
        fail(f"seo: JSON-LD is not valid JSON: {exc}")

# Reader pages: every document the search demo can link to must have a
# human-readable page with a way back and a raw-Markdown link.
knowledge = json.loads((PACK / "index" / "knowledge-index.json").read_text(encoding="utf-8"))
reader_missing = []
for entry in knowledge["entries"]:
    rel = "read/agent-pack/" + (entry["path"][:-3] if entry["path"].endswith(".md") else entry["path"]) + ".html"
    if not (ROOT / rel).is_file():
        reader_missing.append(rel)
if reader_missing:
    fail(f"reader: missing pages for search results: {reader_missing[:3]}")
else:
    sample = (ROOT / "read/agent-pack/protocols/skill-discovery.html").read_text(encoding="utf-8")
    if "Back to ATLAS" not in sample or "raw Markdown" not in sample:
        fail("reader: sample page lacks back link or raw Markdown link")
    else:
        import posixpath

        def _ignore_regex(pattern):
            out, i = [], 0
            while i < len(pattern):
                if pattern.startswith("**", i):
                    out.append(".*"); i += 2
                elif pattern[i] == "*":
                    out.append("[^/]*"); i += 1
                else:
                    out.append(re.escape(pattern[i])); i += 1
            return re.compile("^" + "".join(out) + "$")

        def published(rel):
            """True when .vercelignore lets the deploy serve this path.

            Gitignore semantics, including ! negation: the last matching
            pattern decides. A reader link to a file that exists in the
            repo but is not published is a 404 for every visitor (the
            README screenshots under docs/ were exactly that).
            """
            ignored = False
            for line in (ROOT / ".vercelignore").read_text(
                    encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                negated = line.startswith("!")
                pattern = line[1:] if negated else line
                if pattern.endswith("/"):
                    pattern = pattern[:-1]
                regex = _ignore_regex(pattern)
                parts = rel.split("/")
                candidates = ["/".join(parts[:n])
                              for n in range(1, len(parts) + 1)]
                if any(regex.match(c) for c in candidates):
                    ignored = not negated
            return not ignored

        broken_reader = []
        for page in sorted((ROOT / "read").rglob("*.html")):
            page_text = page.read_text(encoding="utf-8")
            for href in re.findall(r'(?:href|src)="([^"]+)"', page_text):
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href) or \
                        href.startswith("//"):
                    broken_reader.append(
                        f"{page.relative_to(ROOT)} -> unsafe scheme {href}")
                    continue
                target = posixpath.normpath(posixpath.join(
                    page.parent.relative_to(ROOT).as_posix(),
                    href.split("#")[0]))
                if not (ROOT / target).exists():
                    broken_reader.append(f"{page.relative_to(ROOT)} -> {href}")
                elif not published(target):
                    broken_reader.append(
                        f"{page.relative_to(ROOT)} -> {href} "
                        f"(exists but .vercelignore keeps it unpublished)")
        pt_page = ROOT / "read/root/README.pt-BR.html"
        if pt_page.is_file():
            pt_text = pt_page.read_text(encoding="utf-8")
            if '<html lang="pt-BR">' not in pt_text or \
                    "Voltar ao ATLAS" not in pt_text:
                broken_reader.append(
                    "read/root/README.pt-BR.html is not served as pt-BR")
        if broken_reader:
            fail(f"reader: broken local links: {broken_reader[:3]}")
        else:
            ok(f"reader: {len(knowledge['entries'])} search documents have readable pages, all links resolve and are published")

# Renderer allowlist: dangerous schemes must never become clickable in a
# reader page, however they arrive in a future contributed document.
try:
    sys.path.insert(0, str(ROOT / "scripts"))
    from markdown_reader import render_markdown
    probe = render_markdown(
        "<script>alert(1)</script>\n\n"
        "[a](javascript:alert(1)) [b](data:text/html;base64,PHNjcmlwdD4=) "
        "[c](//evil.example/x) [d](vbscript:msgbox) "
        "[e](https://example.com) [f](other.md) [g](#anchor) "
        "![h](data:image/svg+xml;base64,PHN2Zz4=)\n\n"
        '<p><img src="assets/logo.svg" alt="logo" width="72" height="72"></p>',
        lambda href: href)
    if "<script>" in probe or 'href="javascript:' in probe or \
            'href="data:' in probe or 'href="//' in probe or \
            'href="vbscript:' in probe or 'src="data:' in probe:
        fail("reader: renderer let a dangerous scheme through")
    elif 'href="https://example.com"' not in probe or \
            'href="other.md"' not in probe or 'href="#anchor"' not in probe:
        fail("reader: renderer blocked a safe link")
    elif 'src="assets/logo.svg" alt="logo" width="72" height="72"' not in probe:
        fail("reader: renderer dropped a declared logo size")
    else:
        ok("reader: renderer allowlist blocks javascript:/data:// schemes, keeps safe links")
except Exception as exc:  # noqa: BLE001 - report, do not crash the suite
    fail(f"reader: could not probe renderer allowlist: {exc}")

# Deployment config must be valid and must point at files that actually exist;
# a rotted redirect is only discovered by a visitor hitting a 404.
vercel = ROOT / "vercel.json"
if vercel.is_file():
    try:
        cfg = json.loads(vercel.read_text(encoding="utf-8"))
        if cfg.get("outputDirectory") != ".":
            fail("deploy: vercel.json outputDirectory must be '.' for the static site")
        elif cfg.get("installCommand"):
            fail("deploy: vercel.json declares an install step; the site needs none")
        elif cfg.get("buildCommand") != 'python3 -c "import shutil;shutil.make_archive(\'agent-pack\',\'zip\',\'agent-pack\',\'.\')"':
            # agent-pack.zip is gitignored: without this one build step the
            # git deploy serves no zip and /agent-pack.zip 404s (2026-12-30).
            fail("deploy: vercel.json buildCommand must generate agent-pack.zip "
                 "from agent-pack/ (zip is gitignored, never committed)")
        else:
            ok("deploy: vercel.json static config + zip-generating buildCommand")
    except json.JSONDecodeError as exc:
        fail(f"deploy: vercel.json is not valid JSON: {exc}")
else:
    notes.append("deploy: no vercel.json (host-agnostic)")

# Social preview images must exist AND survive .vercelignore, otherwise
# og:image silently 404s for every crawler and the repo card stays blank.
ignore_file = ROOT / ".vercelignore"
ignore_lines = []
if ignore_file.is_file():
    ignore_lines = [ln.strip() for ln in ignore_file.read_text(encoding="utf-8").splitlines()
                    if ln.strip() and not ln.strip().startswith("#")]

og_image = re.search(r'property="og:image"\s+content="([^"]+)"', source)
if not og_image:
    fail("social: no og:image — link previews will be blank")
else:
    url = og_image.group(1)
    rel = re.sub(r"^https?://[^/]+/", "", url)
    problem = None
    if not (ROOT / rel).is_file():
        problem = f"file does not exist: {rel}"
    else:
        for pattern in ignore_lines:
            if pattern.endswith("/") and rel.startswith(pattern):
                problem = f"{rel} is excluded by .vercelignore line {pattern!r} and will 404"
                break
            if pattern == rel:
                problem = f"{rel} is excluded by .vercelignore and will 404"
                break
    if problem:
        fail(f"social: og:image is broken — {problem}")
    else:
        ok(f"social: og:image resolves and is published ({rel})")

canonical = re.search(r'<link rel="canonical" href="([^"]+)"', source)
if not canonical:
    fail("social: no canonical link")
elif "example.invalid" in canonical.group(1):
    fail(f"social: canonical is a placeholder: {canonical.group(1)}")
else:
    ok(f"social: canonical set to {canonical.group(1)}")

# ---------------------------------------------------------------------------
# Claims hygiene: no unsupported quantified promises
# ---------------------------------------------------------------------------

RISKY = [
    (r"\beliminates? hallucination", "claims to eliminate hallucinations"),
    (r"\bguarantee[sd]?\s+(accuracy|correctness|safety)", "claims a guarantee"),
    (r"\bpeer[- ]reviewed\b", "claims peer review"),
    (r"\b\d{1,3}%\s+(more|better|fewer|fewer|faster|reduction)", "quantified improvement without an evaluation"),
]
for pattern, description in RISKY:
    match = re.search(pattern, source, re.I)
    if match:
        fail(f"claims: text {description}: {match.group(0)!r}")

ok("claims: no unsupported quantified promise patterns found")

# ---------------------------------------------------------------------------

for message in notes:
    print(f"  ok   {message}")
if failures:
    print()
    for message in failures:
        print(f"  FAIL {message}")
    print(f"\n{len(failures)} site check(s) failed")
    sys.exit(1)

print(f"\nAll site checks passed ({len(notes)} checks).")
print("Scope: static analysis only — no browser rendering, no screen reader, no live network.")
