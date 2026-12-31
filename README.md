# ATLAS

<p><img src="assets/logo.svg" alt="ATLAS logo" width="72" height="72"></p>

[Português](README.pt-BR.md)

<a href="https://atlas-lg.vercel.app/">
  <img src="assets/social-preview.png" alt="ATLAS — a knowledge guide for AI agents" width="100%">
</a>

A local-first orientation layer for AI agents: a portable knowledge pack plus a
static site that explains it.

ATLAS is **not** a chatbot, not a model, and not a service. It is a set of
Markdown files, a Python CLI, and an optional local MCP server that help an
agent decide what to look up, where to trust, and how to verify its own work,
plus a vetted skill catalog the CLI installs for real:
`atlas install --recommended` fetches the core set (impeccable,
ui-ux-pro-max, superpowers, ponytail, n8n-agent-skills) at the exact audited
pinned ref of each entry, never latest HEAD. The agent you already use stays
in control.

**See it:** https://atlas-lg.vercel.app (or open `index.html` directly).
**How it works:** [HOW-IT-WORKS.md](HOW-IT-WORKS.md) — the mechanism, and its weak points.
**Live clock:** https://atlas-lg.vercel.app/#clock · endpoint https://atlas-lg.vercel.app/api/now · offline command `python3 agent-pack/bin/atlas.py now`.

**Point an agent here:** copy the phrase in [`BOOTSTRAP.md`](BOOTSTRAP.md) — one entry (`AGENTS.md`) for Claude Code, Codex, Gemini, a custom harness, or a web agent via [`llms.txt`](llms.txt).
**Get the pack:** download the repository archive from GitHub (Code → Download ZIP), clone it (the pack is the `agent-pack/` folder), or use the npm package — `npx -p atlas-agent-pack atlas version` or `npm install -g atlas-agent-pack`. No account, no build.

## What is in here

| Path | What it is |
|---|---|
| `site/index.template.html` | The site source: markup, CSS, script. |
| `index.html` | Generated from the template + pack data by `scripts/build_site.py`. Do not edit. |
| `assets/social-preview.png` | 1200×630 link-preview card. |
| `agent-pack/` | The normative source of truth: guidance, protocols, catalog, runtime. |
| `AGENTS.md` / `BOOTSTRAP.md` / `llms.txt` | The single entry: bootstrap, copy-paste phrase per host, machine index. |
| `CHANGELOG.md` / `COMPATIBILITY.md` | Version history; dated per-host status (Muse TESTED 2026-12-29; custom harness and web agent PARTIAL; other hosts DEMO). |
| `scripts/` | Verification. See [Verifying](#verifying). |
| `package.json` / `bin/` | npm packaging for `atlas-agent-pack`: the manifest and thin Node wrappers around the Python CLI/MCP. |
| `docs/archive/` | Historical documents and the earlier PT-BR catalog (`docs/archive/legacy/`). Kept for provenance, not current rules. |
| `read/` | Generated human-readable pages for the Markdown documents. Do not edit; `scripts/build_site.py` regenerates them. |

## Using the pack

> **Heads-up, the npm path needs Python too.** The npm package is a thin
> Node wrapper around the bundled Python CLI, so `npx` only works with
> Node 18+ **and** Python 3.8+ on your PATH. On Windows, where `python3`
> often does not exist, point `ATLAS_PYTHON` at your interpreter first
> (for example `set ATLAS_PYTHON=py` in cmd, or
> `$env:ATLAS_PYTHON = "py"` in PowerShell).

```bash
# Via npm (Node 18+ and Python 3.8+ on your PATH):
npx -p atlas-agent-pack atlas install --recommended   # core skills, pinned refs
npx -p atlas-agent-pack atlas install impeccable       # or one at a time
npx -p atlas-agent-pack atlas list
npx -p atlas-agent-pack atlas search "skill discovery"
npx -p atlas-agent-pack atlas mcp-config
# or install it globally: npm install -g atlas-agent-pack
# then use `atlas` and `atlas-mcp` directly.
```

`atlas install` downloads each catalog entry at its audited `pinned_ref`
(the exact commit that was reviewed, license on the entry) and copies its
skill folders into `~/.agents/skills/` by default. Use `--dir` for another
host folder (for example `.muse/skills`), `--dry-run` to preview, and
`--force` to replace an existing copy; without `--force` nothing is
overwritten. ATLAS's own protocols and skills already ship in the pack.

How installs behave is your choice, made once: the first interactive
`install` asks between **auto** (install without asking, the recommended
default), **ask** (confirm each install) and **catalog** (never install,
only show the entry). The choice is saved in `~/.config/atlas/config.json`
and changeable anytime with `atlas config install-mode <auto|ask|catalog>`;
agents and CI get auto, since calling `install` already was the decision.

```bash
# Read it with any editor, or query it locally from a clone:
python3 agent-pack/bin/atlas.py list
python3 agent-pack/bin/atlas.py search "skill discovery"
python3 agent-pack/bin/atlas.py read protocols/security-and-consent
python3 agent-pack/bin/atlas.py verify          # structural self-check

# Optional local MCP server (stdio, read-only):
python3 agent-pack/bin/atlas.py mcp-config
```

The npm wrappers call the bundled Python scripts; `ATLAS_PYTHON` overrides
the interpreter if `python3` is not the right name on your machine.

That prints a ready-to-paste config for hosts that read an `mcpServers`
JSON block (check your host's docs — some use TOML or a settings UI; the
command/args are the same). The server path is absolute by default because
several hosts ignore a `cwd` field; `--relative` opts into the portable form:

```json
{
  "mcpServers": {
    "atlas": {
      "command": "python3",
      "args": ["/absolute/path/to/agent-pack/bin/atlas-mcp.py"]
    }
  }
}
```

Every command accepts `--json`. Python 3.8+, standard library only. Query
commands are read-only and offline; `install` is the one command that uses
the network and writes, and only into the skills directory you point it at.
Nothing downloaded is ever executed.

## Platform support: TESTED / PARTIAL / DEMO

Local desktop/CLI agents can launch the stdio server. Web agents running in a
provider cloud **cannot** reach your PC through stdio; they need a secured
remote endpoint or an explicit copy of the pack in their own sandbox. None of
that is implemented. Dated status (2026-12-29, `COMPATIBILITY.md`): Muse
(shell + files) `TESTED` for file/CLI/install/MCP-stdio; custom harness and
web agent `PARTIAL`; every other platform entry stays labeled `DEMO` until a
reproducible test is recorded — see
[`agent-pack/knowledge/agent-systems/platform-support-demo.md`](agent-pack/knowledge/agent-systems/platform-support-demo.md).

## What it looks like

| Desktop | Mobile |
|---|---|
| ![The ATLAS site at 1280px](docs/screenshots/desktop-1280.png) | ![The ATLAS site at 390px](docs/screenshots/mobile-390.png) |

![The skill catalog section](docs/screenshots/catalog-1280.png)

These are real captures of the site, rendered in headless Chromium — not
mockups. The pack version they show may lag the current release; see
[Status](#status) for the version that counts.

## Verifying

```bash
python3 scripts/build_agent_pack.py   # regenerate index + zip
bash scripts/check_all.sh             # must end with "All checks passed"
```

Ten steps: pack structure, runtime self-check, index freshness, zip fidelity,
runtime tests, site checks, skill mirror, eval fixture, npm package tarball
and wrapper smoke tests, and — when WebKitGTK is available — browser checks in
a real layout engine (including the live search demo, catalog search and
filters, and the no-JavaScript path). Run `build_agent_pack.py` first after
editing the pack; the suite only verifies.

`scripts/check_site.py` is static analysis; `scripts/test_browser.py` renders
in WebKitGTK. Neither is a screen-reader test. Do not read "checks passed" as
"accessible and verified everywhere".

## Claims policy

This repository does not claim that ATLAS eliminates hallucinations, guarantees
safety, or improves accuracy by any percentage. No evaluation supporting such a
claim exists. `agent-pack/evals/manager-cases.json` specifies behavioral tests;
`scripts/run_evals.py` validates a recording of them. It does not call a model.

## Licenses

Original ATLAS material — text and code — is CC BY 4.0 (a deliberate,
explicit choice for now; a dual license for code is an owner decision, not
assumed here). Third-party skills and standards remain
under their own licenses and are not relicensed here — see [`LICENSE`](LICENSE).
Every catalog entry currently has a license verified at its pinned ref,
with the date recorded in the catalog. The **NOT VERIFIED** rule is
preventive, for future entries: if an entry is ever marked NOT VERIFIED,
it has no confirmed license; do not redistribute it.

## Status

Pack `0.11.0`, knowledge snapshot `2026-12-28`. Experimental. The catalog has 65 entries and 94 registered sources. See
[`CHANGELOG.md`](CHANGELOG.md) and [`COMPATIBILITY.md`](COMPATIBILITY.md)
(Muse TESTED 2026-12-29; custom harness and web agent PARTIAL; other hosts DEMO).
