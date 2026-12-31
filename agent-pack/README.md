# ATLAS Agent Pack

A lightweight, portable orientation and knowledge-retrieval pack for compatible coding/research agents. It does not host a chatbot or execute tasks itself. The user's agent remains the conversational and action-taking interface; this pack guides how it plans, consults evidence, discovers Skills, respects boundaries, and verifies results.

## Local-first runtime

The pack **runs where the agent runs** — in the agent's sandbox or on the user's machine. No account, hosted API, database, or network is required for core use. The website is only the entry point and documentation.

- **Read the files** — `AGENTS.md` → `knowledge/index.md` → the routed note. Works with file access alone.
- **Run the CLI** — `python3 bin/atlas.py search "skill discovery"`, plus `now` (current date/time, offline; live-clock reference https://atlas-lg.vercel.app/#clock, endpoint https://atlas-lg.vercel.app/api/now, command `python3 bin/atlas.py now`, data in `clock.json`), `read`, `list`, `skills find`, `sources`, `verify`, `mcp-config`, `version`. Every command accepts `--json`. Python 3.8+, standard library only. Read-only except `install` (writes skills, uses the network) and `config` (saves the install mode).
- **Optional local MCP** — for MCP-capable hosts, `python3 bin/atlas.py mcp-config` prints a ready-to-paste `mcpServers` block pointing at `bin/atlas-mcp.py`, a minimal read-only MCP server over stdio exposing `atlas_search`, `atlas_read`, `atlas_list`, `atlas_find_skills`, `atlas_sources`, `atlas_verify`. If the host does not support MCP, use the CLI or the Markdown directly.

The CLI searches `index/knowledge-index.json`; if that file is absent it scans the Markdown directly. To regenerate the index after editing notes, run `python3 scripts/build_knowledge_index.py` from the repository root (outside the zip, run `python3 bin/atlas.py verify` instead — it works without the index).

## Platform compatibility status — DEMO

All platform integrations are demos until tested end-to-end on an identified host version, operating system, account tier, and configuration. Local desktop/CLI agents can use stdio when the host can launch local processes. Web agents execute remotely and cannot access the user's PC through stdio; they require a secured remote MCP endpoint or an explicitly provided pack snapshot inside their own sandbox. The current ATLAS server is local stdio only. No remote endpoint, tunnel, authentication service, or cloud upload is implemented. See `knowledge/agent-systems/platform-support-demo.md` for the per-platform matrix, caveats, and test gate.

## Contents

- `clock.json` — live-clock reference: endpoint, site anchor and the commands to find the current date/time; site, files and CLI are checked against it on every update.
- `version.json` — pack version and knowledge snapshot date. Single source of truth; `bin/atlas.py` and the index generator read it.
- `AGENTS.md` — concise workspace-level orientation.
- `.agents/skills/atlas-consult/SKILL.md` — on-demand orchestrator for relevant ATLAS protocols.
- `.agents/skills/atlas-web-studio/SKILL.md` — optional website-building and review workflow router.
- `skills/` — generated web-safe mirror of `.agents/skills/`, used only because static hosts commonly ignore dot-directories. The `.agents/` copy is canonical; never edit the mirror by hand.
- `knowledge/web-studio/` — eight focused knowledge modules for professional website work, with an explicit source ledger and attribution policy; original synthesis, not full upstream Skill copies.
- `bin/atlas.py` / `bin/atlas-mcp.py` — local query and install CLI, and optional read-only stdio MCP server.
- `index/knowledge-index.json` — generated search index (fallback: live scan).
- `knowledge/` — routing index and curated domain notes.
- `protocols/` — task, research, discovery, context, security, verification procedures.
- `catalog/skills.json` — the complete catalog: ATLAS's own skills and protocols plus vetted third-party skills, each with `kind`, trigger, source, license, risk, and (externals) a pinned upstream ref + re-verification date. Install entries with `atlas install <id>` at the audited pinned ref; the site is generated from this file.
- `protocols/agent-awareness.md` + `templates/` — capability inventory, state/handoff, budget, stop/escalation.
- `CHANGELOG.md`, `llms.txt` — version history and machine index for agents pointed at a link.
- `sources/registry.md` — primary references and provenance rules.
- `evals/` — realistic tests for manager behavior (specifications, not achieved results).

## Install / use

Point any agent at the repository root `AGENTS.md` (or `BOOTSTRAP.md` for the copy-paste phrase per host). To use the pack inside another project, copy the **contents of the pack root together**, preserving paths (`AGENTS.md`, `.agents/`, `bin/`, `index/`, `knowledge/`, `protocols/`, `catalog/`, `sources/`, and `evals/`) into a compatible workspace. If that project already has an `AGENTS.md`, review and merge the guidance rather than overwrite it. Then ask the agent to inspect the added pack. Host support and paths differ; do not claim activation unless confirmed. Alternatively, browse the Markdown files directly in the ATLAS site.

The included `atlas-consult` skill is original ATLAS guidance. It is not the Vercel `find-skills` skill. When a skill capability gap exists it routes to the catalog, and `atlas install <id>` fetches the chosen entry at its audited pinned ref.

## Safety and honesty

- `bin/atlas-mcp.py` and the CLI query commands are read-only. `atlas install` downloads catalog skills from GitHub at their pinned refs and writes them to a skills directory (default `~/.agents/skills`); in the default `auto` mode it does not ask first. ATLAS never executes the downloaded code. Running third-party code still requires inspecting the source and explicit user approval.
- The knowledge index is a snapshot (reviewed 2026-12-28). For volatile facts, verify against the live sources in `sources/registry.md` and record the checked date.
- MCP support varies by host; the bundled server implements only core JSON-RPC methods over stdio.

## Publishing model

Markdown files are the source of truth and can be served statically from GitHub/Vercel. The initial pack needs no database, account, telemetry, hosted API, or remote MCP server; the local stdio MCP is included because it adds no hosting or privacy cost. Add remote/hosted APIs only if measured user needs justify the privacy, maintenance, security, and hosting costs.

## Version and review

Pack version: `0.11.0` (web-3d and blender-3d skills; catalog 65 entries; see `CHANGELOG.md`)
Last source review: `2026-12-28`
Status: experimental; not a claim of measured performance improvement.
