# ATLAS npm package — design

Date: 2026-12-18
Status: approved by the human partner (2026-12-18)

## Intent

Publish the ATLAS agent pack on npm as `atlas-agent-pack`, so a user with Node
can run `npx -p atlas-agent-pack atlas …` or install it globally and use `atlas` /
`atlas-mcp` without cloning the repository. The Python runtime stays the single
implementation; npm is only a distribution channel.

## Goals

- `package.json` at the repo root named `atlas-agent-pack`, version equal to
  `agent-pack/version.json` (0.7.9 at the time of writing).
- Ship `agent-pack/` (the normative pack) plus thin Node wrappers for the
  existing Python CLI and MCP server.
- A new check (`scripts/check_npm_package.py`) that validates the manifest,
  builds the real tarball with `npm pack`, asserts its contents, and smoke-tests
  the wrappers from the extracted tarball (CLI, MCP, exit codes, missing
  Python). Wire it into `scripts/check_all.sh` and therefore CI.
- Document npm usage in `README.md` and `README.pt-BR.md`, update `RELEASE.md`
  (version sync rule) and add a CHANGELOG entry.
- Publish `0.7.9` to npm with the token from the desktop file (passed through
  a temporary userconfig, never committed or echoed), then open a PR on
  `lucsdevgg/atlas` explaining the change and the code diff.

## Non-goals

- No rewrite or port of the Python CLI/MCP to JavaScript.
- No change to the pack contract, catalog, site, or pack version.
- No npm publish automation in CI (publishing stays manual, as today).
- No merge of the PR; it stays open for review.

## Constraints

- Python scripts stay Python 3.8+, standard library only (CI parses them with
  the 3.8 grammar).
- Wrappers are stdlib-only Node (>= 18), no dependencies.
- Package contents exclude `__pycache__`, `*.pyc`, `.git`, `agent-pack.zip`,
  site files, and verification scripts.
- Existing checks must keep passing (`bash scripts/check_all.sh`).
- No secrets in the repo, logs, commit messages, or PR body.
- `docs/superpowers/` (spec + plan) stays out of the published Vercel site by
  adding it to `.vercelignore`.

## Approaches

1. **Node wrapper bins (chosen).** `bin/atlas.js` and `bin/atlas-mcp.js` are
   tiny Node scripts that spawn `python3` on the bundled `agent-pack/bin/*.py`,
   forwarding args, stdio, and exit codes. Cross-platform, keeps Python
   canonical, one shared helper `bin/run-python.js`.
2. **Point npm `bin` directly at the `.py` files.** Works on many POSIX
   setups because of the shebang, but relies on executable bits and npm's
   cmd-shim behavior on Windows; adds a fragile platform assumption for no
   gain.
3. **Reimplement the CLI in JavaScript.** Zero Python requirement, but
   duplicates the runtime and drifts from the normative Python code. Rejected
   as out of scope.

## Package layout

- `package.json` — manifest (`name`, `version` mirrored from version.json,
  `license: CC-BY-4.0`, `bin`, `files` whitelist, `engines.node >= 18`,
  `repository`, `homepage`, `bugs`, `publishConfig.access: public`).
- `.npmignore` — excludes `__pycache__/`, `*.pyc`, `*.pyo`, `.DS_Store`.
- `bin/run-python.js` — shared spawn helper; interpreter resolved from
  `ATLAS_PYTHON` or `python3` (POSIX) / `python` (Windows); clear error and
  exit 127 when the interpreter is missing.
- `bin/atlas.js`, `bin/atlas-mcp.js` — entry shims.
- `files`: `bin/`, `agent-pack/`, and root docs/licences the README points to
  (`AGENTS.md`, `BOOTSTRAP.md`, `HOW-IT-WORKS.md`, `COMPATIBILITY.md`,
  `CHANGELOG.md`, `LICENSE`, `NOTICE.md`, `llms.txt`, `README.md`,
  `README.pt-BR.md`).

## Verification

`python3 scripts/check_npm_package.py` is the test harness and check_all step
9/10 (browser becomes 10/10):

- manifest: valid JSON, name, version == `agent-pack/version.json`, license,
  bins exist, files whitelist covers `agent-pack/` and `bin/`.
- tarball (real `npm pack` into a temp dir): required files present
  (`package.json`, `agent-pack/version.json`, both Python bins, `.agents/`
  skills, wrapper bins, `NOTICE.md`); forbidden entries absent (`__pycache__`,
  `.pyc`, `agent-pack.zip`, `.git/`).
- smoke from the extracted tarball with Node: `atlas version --json` matches
  version.json; `atlas search "skill discovery" --json` is non-empty;
  `atlas search "verificação" --json` keeps non-ASCII args; `atlas verify
  --json` succeeds; unknown command propagates a non-zero exit; MCP
  `initialize` + `tools/list` returns the atlas tools; missing Python yields
  exit 127 with a readable message.
- If `npm`/`node` are absent locally the script skips with a clear message
  (same style as the optional browser step); CI runners have Node and run it.

## Publishing and PR

- Branch `feat/npm-package` based on `origin/main` (`8e47c6b`).
- Commit code/docs/checks; publish `atlas-agent-pack@0.7.9` from the branch
  using `npm publish` with a temporary userconfig built from the npm token in
  a local credentials file outside the repository.
- Verify from the registry (`npm view atlas-agent-pack version` and a temp-dir
  `npx -p atlas-agent-pack atlas version --json`).
- Push the branch to `lucsdevgg/atlas` and open a PR whose body explains what
  changed, why, how it was verified, and how to use it.
