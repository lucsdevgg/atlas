# Skill Discovery: Find, assess, recommend, install safely

## Purpose and boundary

Use discovery when the task would materially benefit from reusable specialized instructions or tooling that the current agent lacks. Skills package workflows/instructions; they do not add model intelligence automatically, guarantee results, or necessarily provide executable tools. Search the ecosystem rather than limiting recommendations to ATLAS or the platform author's repositories.

## Discovery path

1. Translate the user's need into a short capability query (task + domain + desired outcome).
2. If available, use Vercel Labs' `find-skills` workflow and Skills CLI: `npx skills find <specific query>`. The CLI is a discovery/package tool for the skills ecosystem, not a source of independent quality assurance.
3. Search relevant trusted repositories and official vendor/maintainer collections. If CLI or network access is unavailable, say so and use the available website/search tools; do not pretend to have run the CLI.
4. Open the skill's original repository and inspect `SKILL.md`, supporting files, scripts, license, recent changes, and any security notes. A marketplace page is for discovery, not sufficient review.
5. Compare a shortlist (usually no more than 3) against the task and existing capability. Mention why each fits, tradeoffs, provenance, and what was not verified.
6. Recommend installation only if it helps beyond direct execution. Show the exact command and scope (project or user-level) after verifying them against current CLI docs.
7. Obtain explicit approval before installing, running bundled scripts, or granting new permissions. Never add `-y` or global flags just to bypass review unless user explicitly requests that scope.
8. After installation, inspect the installed content and verify the agent can discover it. Do not claim it is active in this session unless the host confirms it.

## Vercel Find Skills reference

The Vercel Labs repository provides a `find-skills` meta-skill for discovering skills with the Skills CLI. Official source: `https://github.com/vercel-labs/skills/tree/main/skills/find-skills`. The documented manual install command is `npx skills add vercel-labs/skills --skill find-skills`; verify the latest instructions before use. The website `https://skills.sh/` is a discovery/catalog surface; consult the original repo for authoritative content and licensing.

Since Skills CLI v1.12.1 (2026-12-21; registry S91), `add`/`update`/`use`
run a risk-tier security audit: interactive runs prompt on flagged skills
(default No), non-interactive/host-agent runs warn on medium/high and block
CRITICAL findings (`SKILLS_AUDIT_BLOCKED`) — but `-y`/`--bypass-audit`
bypasses that block, so step 7 above is now also an audit rule: never pass
`-y` without the user's explicit request. `skills install` from a lockfile
skips audits entirely, so a lockfile is only as trustworthy as its review.
The same release standardized the universal `.agents/skills` directory and
added `skills migrate` to consolidate legacy agent directories.

## Portable packages: Agent Plugins / Interoperable Context

Since Dec 2026 the ecosystem also packages capability as **Agent Plugins**
(spec 1.0.0, registry S45): a directory with a required `plugin.json`
(closed schema), optional `skills/` (`SKILL.md` in immediate children) and
optional `mcp.json` — exactly two portable component types, skills and MCP
servers. The **Interoperable Context** letter (S46) names MCP, `AGENTS.md`,
Agent Skills and Agent Plugins as shared foundations; it is a direction
statement with a working group, not a spec with deadlines or governance.

Portable ≠ safe. The spec deliberately leaves installation, permissions and
trust to each client, so a well-formed package proves format, not intent.
Before installing any plugin, audit every component as you would a skill:
read `plugin.json`, each `SKILL.md`, every bundled script, and `mcp.json`
(server commands, URLs, environment variables it expects). An MCP server
entry is executable capability with the client's permissions — approve it
explicitly, never as a side effect of installing the skills beside it.

## Skills served by an MCP server (Skills over MCP)

An MCP server can now serve Agent Skills beside its tools through the
official `io.modelcontextprotocol/skills` extension (SEP-2640 Final;
extension specification still Beta over MCP 2026-07-28; registry S78).
The server declares the extension plus `resources`; `skills/list` and
`skills/get` return metadata only (skill:// URI, frontmatter, and a file
manifest with SHA-256 digest and size per file), and the body is read on
demand via `resources/read`. Real clients shipped it in Dec 2026
(Postman support 2026-12-11; Claude Code generally available in
v2.1.353, 2026-12-18; S79).

Security law — a served skill is remote instructions, not local config:

- The manifest digest comes from the same server, unsigned: a matching
  digest proves consistency with what the server declared, never that
  the skill is safe or authentic.
- Approval is per manifest/version: if the manifest changes, prior
  approval is void — re-audit and re-approve before loading.
- A served skill must stay visibly marked with its origin server, never
  indistinguishable from a local, owner-reviewed skill.
- The server can change the skill at any time, and a skill can direct
  the agent to run code: connect only to trusted servers, audit
  `SKILL.md` and bundled files before approving, and apply the same
  rubric below as for any third-party skill.

## Assessment rubric (qualitative, evidence-backed)

Assess each item; do not manufacture a numeric “trust score”:

- **Fit:** task match is specific, not merely keyword overlap.
- **Scope:** clear activation conditions, boundaries, fallbacks, and expected output.
- **Evidence:** sources, author, maintainer, examples, tests/evals, and update history are inspectable.
- **Supply-chain risk:** scripts/dependencies/network/secret access are identified; review before execution.
- **License:** explicit license and permissions verified in repo; `unknown` if absent/unclear.
- **Compatibility:** required runtime, agent clients, permissions, and platform constraints.
- **Maintenance:** last release/commit and open compatibility issues; old does not automatically mean unsafe, new does not automatically mean trustworthy.
- **Redundancy:** whether an existing skill or direct research already solves the problem with less overhead.

Install counts, stars, and catalog ranking can help prioritize discovery but are not proof of quality, safety, or correctness.

## What to show the user

Only show choices when installation or workflow preference matters. Keep the recommendation concise:

```text
Recommended: <skill> — <why it helps this task>.
Source: <original repository/file> | License: <verified / unknown>.
Requirements / risk: <short note>.
Install: <exact command> (not run; approval needed).
```

If no useful skill exists, say so and continue using the agent's available capability, or suggest creating a focused skill only after a repeatable workflow is demonstrated.
