# ATLAS Compatibility Matrix

Dated claims only. A host leaves `DEMO` when a reproducible test is recorded
here: host version, OS, date, entry surface used, and what was observed.
Until then, "should work" is a hypothesis, not support.

Last updated: **2026-12-29** · Pack: **0.11.0**

| Host | Entry surface | Skills | Local MCP (stdio) | Status |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` → `@AGENTS.md` | copy folder to project skills dir | via `mcp-config` output | DEMO — not tested |
| Codex | `AGENTS.md` native | `.agents/skills/` convention | via `mcp-config` output | DEMO — not tested |
| Gemini CLI | `GEMINI.md` pointer | copy folder | via `mcp-config` output | DEMO — not tested |
| Cursor | `AGENTS.md` | copy folder | `mcpServers` JSON | DEMO — not tested |
| Copilot | `.github/muse-instructions.md` pointer + `AGENTS.md` | varies by surface | varies | DEMO — not tested |
| Custom harness | `AGENTS.md` + JSON data files / CLI `--json` | read `SKILL.md` files | optional | PARTIAL 2026-12-29 — CLI/JSON/MCP contract exercised by the Muse harness, not an independent harness |
| Web agent (no shell) | copy-paste phrase / `llms.txt` fetch | fetched `SKILL.md` text | cannot reach local stdio | PARTIAL 2026-12-29 — cold agent used the homepage catalog; following external bootstrap links was blocked by its safety check, so llms→AGENTS is not proven |
| Chat-only / weak model | pasted minimal block (`BOOTSTRAP.md`) | pasted skill text | no | DEMO — not tested |
| Muse agent (Meta), shell + files | root `AGENTS.md` read from a local clone; `llms.txt`/`BOOTSTRAP.md` fetched 200 | installed a pinned skill into a clean dir (7 `SKILL.md`) | stdio initialize + tools/list answered (`atlas-local` 0.11.0) | TESTED 2026-12-29 for file/CLI/install/MCP-stdio; MCP inside a host UI not tested |

## Recording a test (how a row stops being DEMO)

Append a row below; do not edit history.

| Date | Host + version | OS | Pack | Surface | Observed |
|---|---|---|---|---|---|
| 2026-12-18 | Muse agent (Meta); host version not exposed to the agent | Linux x86_64 VM, Python 3.12.3 | 0.7.8 | Local clone: root `AGENTS.md`, `agent-pack/catalog/skills.json`, CLI, build and checks | Read the bootstrap and catalog, ran `atlas.py version` (reported pack v0.7.8, snapshot 2026-12-17) and `atlas.py search "skill discovery"` (8 ranked results, top hit `protocols/skill-discovery`), then `bash scripts/check_all.sh` on the clean main tree: All checks passed, with the WebKitGTK browser step skipped locally (not installed). The agent then used the pack guidance to review and patch this repository. Not covered: MCP stdio, skill installation, any other host. |

| 2026-12-29 | Muse agent (Meta); host version not exposed to the agent | Linux x86_64 VM, Python 3.12.3, Node v24.22.1 | 0.11.0 (snapshot 2026-12-28) | Live site fetch, npm CLI, clean-dir install, MCP stdio, cold agent | Fetch 200: `llms.txt`, `AGENTS.md`, `BOOTSTRAP.md`, this file, `/api/now` live clock. `npx atlas-agent-pack@0.11.0`: version, `search "web 3d"` (web-3d #1), `skills find "web 3d"` (web-3d first), `verify` PASS, `mcp-config` printed. Clean empty dir: `atlas install ponytail --dir .agents/skills --yes` installed 7 `SKILL.md` from the audited pin. MCP stdio `initialize` + `tools/list` answered as `atlas-local` 0.11.0. Cold agent given only "Use o Atlas: https://atlas-lg.vercel.app" plus a small task found web-3d, the mobile budget and the router-first step from the homepage catalog; its safety check blocked following external bootstrap links, so the llms→AGENTS path is NOT proven by a cold agent. Not covered: Claude Code, Codex, Gemini CLI, Cursor, Copilot, chat-only/weak model (hosts unavailable here), MCP inside a real host UI. |

## Notes

- Entry-file conventions (which file each host loads) change between host
  versions; re-check the host's own docs at point of use.
- The MCP server is local stdio, read-only, core methods only. No remote
  endpoint exists; web agents cannot reach your machine through it.
