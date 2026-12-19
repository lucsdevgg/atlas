# ATLAS npm package Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish the ATLAS pack on npm as `atlas-agent-pack@0.7.9` with Node wrapper bins, a tarball smoke-test check wired into `check_all.sh`, docs, and a PR explaining the change.

**Architecture:** npm ships `agent-pack/` plus tiny Node wrappers that spawn `python3` on the existing Python CLI/MCP. A new stdlib-only Python check builds the real tarball with `npm pack`, inspects it, and smoke-tests the wrappers. Everything is verified locally, then published and pushed as a PR.

**Tech Stack:** Node >= 18 (stdlib only), Python 3.8+ (stdlib only), npm CLI, git, GitHub REST API.

**Spec:** `docs/superpowers/specs/2026-12-18-npm-package-design.md`

## Global Constraints

- Package name `atlas-agent-pack`; version must equal `agent-pack/version.json` (currently `0.7.9`).
- `package.json` license `CC-BY-4.0`; repository `https://github.com/lucsdevgg/atlas`; homepage `https://atlas-lg.vercel.app`.
- Wrappers: Node >= 18, no dependencies, forward args + stdin/stdout/stderr + exit code; interpreter from `ATLAS_PYTHON`, else `python3` (POSIX) / `python` (Windows).
- New Python scripts must parse as Python 3.8 (CI enforces) and use stdlib only.
- Tarball must not contain `__pycache__`, `*.pyc`, `agent-pack.zip`, or `.git`.
- No secrets in repo, logs, commits, or PR body; npm token goes through a temporary `--userconfig` file with 0600 perms and is deleted afterwards.
- Do not merge the PR; do not bump the pack version.

## Review Focus

- Missing Python interpreter: `atlas` should print one actionable line naming `ATLAS_PYTHON` and exit 127.
- Arguments with spaces/non-ASCII (`search "verificação" --json`): must arrive intact at Python through the wrapper.
- Unknown subcommand/argparse error: wrapper must exit non-zero with the same code as Python.
- MCP handshake over stdio through the Node wrapper: newline-delimited JSON in/out must work end-to-end, not only for the direct `.py` script.
- Tarball hygiene: an untracked `agent-pack/bin/__pycache__` on the dev machine must not leak into `npm pack`.

---

### Task 1: Package manifest, wrappers, and package check

**Files:**
- Create: `bin/run-python.js`, `bin/atlas.js`, `bin/atlas-mcp.js`
- Create: `package.json`, `.npmignore`
- Create: `scripts/check_npm_package.py`
- Test: `python3 scripts/check_npm_package.py`

**Interfaces:**
- `bin/run-python.js` exports `runPython(relativeScript: string, argv: string[]): void`.
- `bin/atlas.js` calls `runPython('agent-pack/bin/atlas.py', process.argv.slice(2))`.
- `bin/atlas-mcp.js` calls `runPython('agent-pack/bin/atlas-mcp.py', process.argv.slice(2))`.
- `scripts/check_npm_package.py` exits 0 on success, non-zero on failure; prints a skip line and exits 0 when `npm`/`node` are unavailable.

- [ ] **Step 1: Write the failing check**

Create `scripts/check_npm_package.py` (Python 3.8 compatible, `unittest`, stdlib only) with tests:
  - `test_manifest`: `package.json` name `atlas-agent-pack`, version == `agent-pack/version.json`, `license == "CC-BY-4.0"`, `bin.atlas == "bin/atlas.js"`, `bin["atlas-mcp"] == "bin/atlas-mcp.js"`, both bin files exist, `files` includes `"bin/"` and `"agent-pack/"`, `engines.node == ">=18"`.
  - `setUpClass`: create temp dir, run `npm pack --json --pack-destination <tmp>` with `cwd=ROOT`, find the single `.tgz`, extract with `tarfile.open(..., "r:gz")` into temp dir; skip class with `unittest.SkipTest` if `shutil.which("npm")` or `shutil.which("node")` is None.
  - `test_tarball_contents`: extracted `package/` contains `package.json`, `agent-pack/version.json`, `agent-pack/bin/atlas.py`, `agent-pack/bin/atlas-mcp.py`, `agent-pack/.agents/skills/atlas-consult/SKILL.md`, `bin/atlas.js`, `bin/atlas-mcp.js`, `bin/run-python.js`, `NOTICE.md`; no member contains `__pycache__`, ends with `.pyc`, ends with `agent-pack.zip`, or contains `/.git/`.
  - `test_cli_smoke`: `node bin/atlas.js version --json` parses as JSON with `version` equal to version.json; `node bin/atlas.js search "skill discovery" --json` exits 0 and yields non-empty results; `node bin/atlas.js search "verificação" --json` exits 0 and parses as JSON; `node bin/atlas.js verify --json` exits 0.
  - `test_exit_code_propagates`: `node bin/atlas.js not-a-command` returns non-zero.
  - `test_missing_python`: run `node bin/atlas.js version` with env `ATLAS_PYTHON=atlas-no-such-python`; return code 127 and stderr contains `ATLAS_PYTHON`.
  - `test_mcp_handshake`: feed `bin/atlas.js`-equivalent MCP wrapper two JSON lines (`initialize` with protocolVersion `2024-11-05`, then `tools/list` id 2); parse stdout JSON lines; expect responses for ids 1 and 2 and tool names include `atlas_search` and `atlas_read`.

- [ ] **Step 2: Run it to confirm failure**

Run: `python3 scripts/check_npm_package.py`
Expected: FAIL/ERROR because `package.json`, `bin/`, and wrappers do not exist yet.

- [ ] **Step 3: Create `package.json`, `.npmignore`, and the wrappers**

`package.json`: `name` `atlas-agent-pack`, `version` `0.7.9`, `description` from the repo README one-liner, `license` `CC-BY-4.0`, `author` `Lucas Gabriel (lucsdevgg)`, `homepage`, `repository` (`git+https://github.com/lucsdevgg/atlas.git`), `bugs`, `keywords` (`ai-agents`, `agent-skills`, `mcp`, `knowledge-base`, `prompt-engineering`, `local-first`, `developer-tools`), `bin` map, `files` whitelist (`bin/`, `agent-pack/`, `AGENTS.md`, `BOOTSTRAP.md`, `HOW-IT-WORKS.md`, `COMPATIBILITY.md`, `CHANGELOG.md`, `LICENSE`, `NOTICE.md`, `llms.txt`, `README.md`, `README.pt-BR.md`), `engines.node` `>=18`, `publishConfig.access` `public`.

`.npmignore`: `__pycache__/`, `*.pyc`, `*.pyo`, `.DS_Store`.

`bin/run-python.js`: `spawn(python, [script, ...argv], { stdio: 'inherit' })`; on child `error` with `ENOENT` print `atlas: could not find Python interpreter "<python>". ATLAS needs Python 3.8+; install it or set ATLAS_PYTHON to its path.` and `process.exit(127)`; other errors exit 1; on `exit(code, signal)` re-kill self with signal or exit `code ?? 1`. `chmod +x bin/*.js`.
`bin/atlas.js` / `bin/atlas-mcp.js`: `#!/usr/bin/env node` + `require('./run-python').runPython(...)`.

- [ ] **Step 4: Run the check to verify it passes**

Run: `python3 scripts/check_npm_package.py`
Expected: `npm package checks passed` (and no `.pyc`/`__pycache__` in the tarball listing).

- [ ] **Step 5: Commit**

```bash
git add package.json .npmignore bin/ scripts/check_npm_package.py
git commit -m "feat(npm): package ATLAS as atlas-agent-pack with Node wrappers"
```

---

### Task 2: Wire into check_all, docs, release policy, changelog

**Files:**
- Modify: `scripts/check_all.sh` (renumber to 1/10..10/10; insert step 9/10 `run "check_npm_package.py" "$PY" scripts/check_npm_package.py`; browser becomes 10/10)
- Modify: `README.md`, `README.pt-BR.md`
- Modify: `RELEASE.md`, `CHANGELOG.md`
- Modify: `.vercelignore`

**Interfaces:** none (docs + shell step).

- [ ] **Step 1: Update `scripts/check_all.sh`**

Add the npm check as step 9/10 before the browser step (now 10/10); update every `x/9` header to `x/10`.

- [ ] **Step 2: Update docs**

`README.md`:
- "Get the pack" line mentions npm as an alternative (`npx -p atlas-agent-pack atlas version` / `npm install -g atlas-agent-pack`).
- "Using the pack" adds an npm block showing `npx -p atlas-agent-pack atlas list|search|mcp-config` and notes Node 18+ plus Python 3.8+; keep the Python direct commands.
- "Verifying" says Ten steps and mentions the npm tarball check; `check_all` regenerates index + zip unchanged.
- "What is in here" adds `package.json` / `bin/` row.
`README.pt-BR.md`: parity with the same sections ("Dez etapas", npm block).
`RELEASE.md`: add `package.json` row in the version table (must equal `version.json`, enforced by `check_npm_package.py`).
`CHANGELOG.md` under `## Unreleased` -> `### Added`: npm distribution entry (`atlas-agent-pack` 0.7.9, wrappers, check).
`.vercelignore`: add `docs/superpowers/` with a comment that process docs are not published.

- [ ] **Step 3: Run the full suite**

Run: `bash scripts/check_all.sh`
Expected: ends with `All checks passed` (browser step may SKIP without WebKitGTK).

- [ ] **Step 4: Commit**

```bash
git add scripts/check_all.sh README.md README.pt-BR.md RELEASE.md CHANGELOG.md .vercelignore docs/superpowers
git commit -m "docs(npm): document atlas-agent-pack and wire package check into CI"
```

---

### Task 3: Publish to npm, push branch, open PR

**Files:** none (registry + GitHub side effects).

**Interfaces:** npm registry package `atlas-agent-pack@0.7.9`; PR on `lucsdevgg/atlas` from `feat/npm-package` into `main`.

- [ ] **Step 1: Pre-flight publish dry run**

Run: `npm pack --dry-run` in repo root; inspect file list (expected: `bin/*`, `agent-pack/**`, included root docs, no pycache/zip/scripts/site).
Check package name availability: `python3 -c "import urllib.request; urllib.request.urlopen('https://registry.npmjs.org/atlas-agent-pack')"` must 404 (or `npm view atlas-agent-pack` fails 404).

- [ ] **Step 2: Publish with token from the desktop file**

In a shell (never echoing the token), extract the `npm_…` token from a local credentials file outside the repository into a 0600 temp npmrc in `/tmp/opencode`, run `npm publish --userconfig <tmp> --access public`; delete the temp file. Expected: `+ atlas-agent-pack@0.7.9`.

- [ ] **Step 3: Verify from the registry**

Run `npm view atlas-agent-pack version dist.tarball` (expect `0.7.9`), and in a temp dir with npm cache allowed run `npx -p atlas-agent-pack atlas version --json` (expect `version: 0.7.9`).

- [ ] **Step 4: Push branch and open PR**

Push `feat/npm-package` to `origin` (via git push if network works; else GitHub REST API). Create PR with `GITHUB_TOKEN` from the desktop file (`POST /repos/lucsdevgg/atlas/pulls`, head `micsxnn:feat/npm-package`, base `main`) with a body in Portuguese explaining:
  - what was added (manifest, wrappers, `.npmignore`, check script, check_all step, docs/RELEASE/CHANGELOG, spec/plan docs excluded from Vercel),
  - exact code changes per file,
  - verification evidence (`check_npm_package.py`, `check_all.sh`, `npm view`, `npx` smoke),
  - npm package name/version published and that it stays public,
  - note that the PR is not merged and publishing was done from this branch.
Verify PR URL responds 200 and `head.sha` matches the pushed commit.

- [ ] **Step 5: Report back**

Post the PR URL, published npm coordinates, and the real command outputs (no secrets).
