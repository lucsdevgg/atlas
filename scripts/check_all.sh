#!/usr/bin/env bash
# Run every ATLAS check in sequence. Exit non-zero on the first failure.
# Usage: bash scripts/check_all.sh [--quiet]
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2
PY="${PYTHON:-python3}"
FAILED=0
QUIET="${1:-}"

step() { printf '\n\033[1m== %s ==\033[0m\n' "$*"; }
ok()   { printf '  \033[32mOK\033[0m  %s\n' "$*"; }
bad()  { printf '  \033[31mFAIL\033[0m %s\n' "$*"; FAILED=1; }

run() {  # run <label> <command...>
  local label="$1"; shift
  if out=$("$@" 2>&1); then
    if [ "$QUIET" != "--quiet" ]; then ok "$label"; fi
  else
    bad "$label"
    printf '%s\n' "$out" | sed 's/^/        /'
  fi
}

step "1/12 Pack structure validation"
run "validate_agent_pack.py" "$PY" scripts/validate_agent_pack.py

step "2/12 Runtime self-check (atlas.py verify)"
run "atlas.py verify" "$PY" agent-pack/bin/atlas.py verify

step "3/12 Knowledge index is up to date"
# --check compares without rewriting: a check that mutates the tree hides
# exactly the drift it exists to catch.
run "index matches sources and version.json" "$PY" scripts/build_knowledge_index.py --check

step "4/12 Distributed zip matches the folder"
run "agent-pack.zip is current" "$PY" scripts/verify_zip_fidelity.py

step "5/12 Runtime tests (security + CLI contract)"
run "test_runtime.py" "$PY" scripts/test_runtime.py

step "6/12 Site checks (a11y, contrast, catalog sync, links)"
run "check_site.py" "$PY" scripts/check_site.py

step "7/12 Generated artifacts are current"
run "skill mirror up to date" "$PY" scripts/sync_skill_mirror.py --check
run "index.html current with template" "$PY" scripts/build_site.py --check

step "8/12 Eval fixture is runnable"
run "eval cases load" "$PY" scripts/run_evals.py --list

step "9/12 npm package (manifest + real tarball smoke test)"
run "check_npm_package.py" "$PY" scripts/check_npm_package.py

step "10/12 Cross-surface consistency"
run "check_consistency.py" "$PY" scripts/check_consistency.py

step "11/12 Browser render (optional — needs WebKitGTK + xvfb)"
if command -v xvfb-run >/dev/null 2>&1 && "$PY" -c "import gi; gi.require_version('WebKit2','4.1')" 2>/dev/null; then
  if out=$(xvfb-run -a "$PY" scripts/test_browser.py 2>&1); then
    [ "$QUIET" != "--quiet" ] && ok "test_browser.py ($(printf '%s' "$out" | grep -c '^  ok') checks)"
  else
    bad "test_browser.py"
    printf '%s\n' "$out" | tail -40 | sed 's/^/        /'
  fi
else
  printf '  \033[33mSKIP\033[0m no WebKitGTK/xvfb — browser checks not run (install python3-gi gir1.2-webkit2-4.1 xvfb)\n'
fi

step "12/12 Marketplace feed"
run "check_marketplace_catalog.py" "$PY" scripts/check_marketplace_catalog.py
if command -v node >/dev/null 2>&1; then
  run "skills-api.test.js" node tests/skills-api.test.js
  run "now.test.js" node tests/now.test.js
else
  printf '  \033[33mSKIP\033[0m node not available — api/skills handler tests not run\n'
fi

step "Result"
if [ "$FAILED" -ne 0 ]; then
  printf '\033[31mCHECKS FAILED\033[0m\n'
  exit 1
fi
printf '\033[32mAll checks passed\033[0m\n'
