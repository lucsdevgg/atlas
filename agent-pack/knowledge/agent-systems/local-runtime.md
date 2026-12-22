# Running ATLAS locally: pack, CLI, and optional local MCP

> Scope: how an agent consumes the ATLAS pack at runtime on the user's machine or inside the agent's own sandbox. Local-first by design: no hosted service, account, or network is required for core use.  
> Status: researched synthesis + shipped implementation (pack v0.5.0)  
> Last researched: 2026-12-05  
> Review trigger: changes to the MCP stdio transport, the Agent Skills spec, or a host's local-command/MCP support

## Short answer

ATLAS runs where the agent runs. The pack ships three consumption modes over the same Markdown source of truth: (1) plain files an agent can read, (2) `bin/atlas.py`, a dependency-free CLI the agent can execute in its sandbox, and (3) `bin/atlas-mcp.py`, an optional minimal MCP server over stdio for hosts that support local MCP servers. None of them is a chatbot or executes tasks. Only the CLI `install` command installs Skills, downloading them from GitHub.

## The three consumption modes

| Mode | What the agent does | Best for | Requirements |
|---|---|---|---|
| Read Markdown | Open `AGENTS.md`, `knowledge/index.md`, then the routed note | Hosts without shell or MCP support | File access |
| Local CLI | `python3 <pack>/bin/atlas.py search "..."` (also `read`, `list`, `skills find`, `sources`, `verify`; all accept `--json`) | Agents that can run local commands in their sandbox | Python 3.8+; file access |
| Local MCP (stdio) | Add the config printed by `bin/atlas.py mcp-config` to the host's MCP settings; call `atlas_search`, `atlas_read`, `atlas_list`, `atlas_find_skills`, `atlas_sources`, `atlas_verify` | Hosts with MCP support | Python 3.8+; host MCP support |

The CLI searches a generated index (`index/knowledge-index.json`). If that file is missing — e.g. a fresh extraction before the index was rebuilt — the CLI falls back to scanning the Markdown directly, so the pack still works.

## Why local-first

- **No privacy cost:** nothing leaves the machine. No telemetry, account, database, or hosted endpoint.
- **Works offline**, including inside an agent's sandboxed workspace, which stays separate from the library.
- **Nothing to host or maintain:** the website is only the entry point and documentation; the pack is the product.
- A remote MCP server (Streamable HTTP transport) can be added later if a measured need justifies hosting, security review, and privacy tradeoffs. It is not required for ATLAS to be useful, so it is not part of the initial pack.

## Boundaries and honest limits

- The MCP server and the CLI query commands are **read-only**. `atlas install` is the exception: it downloads catalog skills at pinned refs and writes them to a skills directory. Neither runs third-party code.
- Running any code — including ATLAS's own scripts — is still an action. On first use the agent should say what it is about to run; per `../../protocols/security-and-consent.md`, executing *third-party* code always requires explicit user approval; installing follows the saved install mode.
- The knowledge index is a **snapshot** (reviewed 2026-12-05). For volatile facts (versions, pricing, security advisories, current support), the agent must verify against the live sources listed by `atlas.py sources` / `../../sources/registry.md` and record the checked date. Do not present snapshot content as current without checking.
- MCP support varies by host. The bundled server implements the core JSON-RPC methods (`initialize`, `ping`, `tools/list`, `tools/call`) over stdio and nothing more. Hosts that require resources, prompts, sampling, or newer spec revisions may not be fully satisfied — in that case use the CLI or read the Markdown directly.
- The pack cannot force an agent to behave well, and adds no capability the host does not already allow (file access, shell, MCP). Confirm what the host supports instead of assuming.

## Verification

- `python3 bin/atlas.py verify` — structural self-check: required files, index integrity, catalog fields, and that both `bin/` scripts compile.
- MCP harness test: pipe newline-delimited JSON-RPC (`initialize`, `notifications/initialized`, `tools/list`, `tools/call`) into `python3 bin/atlas-mcp.py` and inspect the responses. This was run during pack assembly on 2026-11-28; re-run it after any change to `bin/`.
- Behavioral evaluation of the pack in real agents is specified in `../../evals/manager-cases.json`. Those are test specifications, not achieved results; no performance improvement is claimed until evaluations are actually run and documented.

## Sources

- MCP specification — transports (stdio vs Streamable HTTP): https://modelcontextprotocol.io/specification/2026-07-28/basic/transports
- MCP registry — publishing remote servers (option documented, not required): https://modelcontextprotocol.io/registry/remote-servers
- Vercel — deploy MCP servers to Vercel (remote hosting option with function-duration limits; not used by the local-first pack): https://vercel.com/docs/mcp/deploy-mcp-servers-to-vercel
- Agent Skills specification: https://agentskills.io/specification
- AGENTS.md convention: https://agents.md/

Synthesis note: stdio was chosen because the client launches the server as a local subprocess, which matches the local-first model; remote Streamable HTTP hosting remains an option, not a requirement.


## Web agents and cloud sandboxes — DEMO only

The local stdio server is available only to a host that can launch a process on the same machine. Web agents run on provider infrastructure and cannot reach this PC through stdio. The web route needs a separately deployed, authenticated HTTPS MCP service; that service does not exist in this pack. A sandbox can instead receive an explicitly uploaded/copy-mounted pack snapshot, subject to the provider's data handling and network policies. That is not live access to local files.

All platform integrations are marked **DEMO / unverified** in `platform-support-demo.md` until tested against the exact host build, OS, plan and path. Never expose the current local server directly to a network.
