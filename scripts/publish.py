#!/usr/bin/env python3
"""Create the GitHub repo and a Vercel deployment for this project.

This script does the two things that need credentials, and nothing else. It
does NOT run as part of the checks and it never runs on its own.

  --check-only     validate the plan and config, no network, no side effects
  --dry-run        show every request it would send, send nothing
  --run            actually create the repo and deploy

Requirements:
  GITHUB_TOKEN     a personal access token with `repo` scope (classic) or
                   `Administration: write` + `Contents: write` (fine-grained)
  VERCEL_TOKEN     a Vercel access token from Account Settings -> Tokens

Both are read from the environment. Never pass them as arguments: arguments
end up in shell history and process lists.

Typical sequence:
  python3 scripts/publish.py --check-only          # safe, offline
  GITHUB_TOKEN=... VERCEL_TOKEN=... \\
    python3 scripts/publish.py --run --github-user YOUR_USER --vercel-team my-team
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_NAME = "atlas"
DESCRIPTION = (
    "Local-first orientation layer for AI agents: a portable knowledge pack, "
    "a CLI that installs catalog skills at audited pinned refs, and an optional stdio MCP server."
)
TOPICS = ["ai-agents", "agent-skills", "mcp", "knowledge-base", "prompt-engineering",
          "static-site", "developer-tools", "local-first"]
HOMEPAGE = ""  # filled in after the first Vercel deploy

GITHUB_API = "https://api.github.com"
VERCEL_API = "https://api.vercel.com"


# ---------------------------------------------------------------------------
# Plan / validation (no network)
# ---------------------------------------------------------------------------

def validate() -> list:
    """Return a list of problems; empty means the project is ready to publish."""
    problems = []

    required = ["index.html", "agent-pack", "README.md", "LICENSE",  # zip: generated at deploy, gitignored
                "scripts/check_all.sh", "vercel.json", ".vercelignore"]
    for rel in required:
        if not (ROOT / rel).exists():
            problems.append(f"missing required file: {rel}")

    try:
        cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
        if cfg.get("outputDirectory") != ".":
            problems.append("vercel.json outputDirectory must be '.' for the static site")
        if cfg.get("buildCommand") != 'python3 -c "import shutil;shutil.make_archive(\'agent-pack\',\'zip\',\'agent-pack\',\'.\')"':
            problems.append("vercel.json buildCommand must generate agent-pack.zip "
                            "at deploy (zip is gitignored, never committed)")
    except (json.JSONDecodeError, OSError) as exc:
        problems.append(f"vercel.json unreadable: {exc}")

    # A publish must never carry secrets or the raw planning notes.
    ignore = (ROOT / ".vercelignore").read_text(encoding="utf-8")
    for must_ignore in ("docs/", "scripts/", ".git/"):
        if must_ignore not in ignore:
            problems.append(f".vercelignore does not exclude {must_ignore}")

    # The zip must match the folder, otherwise the download is stale.
    zip_check = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_zip_fidelity.py")],
        capture_output=True, text=True,
    )
    if zip_check.returncode != 0:
        problems.append("agent-pack.zip is not in sync with agent-pack/ "
                        "(run scripts/build_agent_pack.py)")

    # Git must be clean: we publish a commit, not a working tree.
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True)
    if status.stdout.strip():
        problems.append("working tree is dirty; commit before publishing")

    if not (ROOT / ".git").is_dir():
        problems.append("not a git repository")

    return problems


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def request(url: str, token: str, method: str = "GET", payload: dict | None = None,
            dry_run: bool = False, api: str = "github") -> dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json" if api == "github" else "application/json",
        "User-Agent": "atlas-publish",
    }
    if api == "github":
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    body = json.dumps(payload).encode() if payload is not None else None
    if body:
        headers["Content-Type"] = "application/json"

    if dry_run:
        print(f"    [dry-run] {method} {url}")
        if payload:
            print(f"              payload: {json.dumps(payload)[:200]}")
        return {"dry_run": True}

    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            raw = response.read().decode()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode()[:400]
        raise SystemExit(f"error: {method} {url} -> HTTP {exc.code}\n{detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"error: cannot reach {url}: {exc.reason}") from exc


def git(*args: str, dry_run: bool = False) -> str:
    if dry_run:
        print(f"    [dry-run] git {' '.join(args)}")
        return ""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"error: git {' '.join(args)}\n{result.stderr.strip()}")
    return result.stdout.strip()


# ---------------------------------------------------------------------------
# Steps
# ---------------------------------------------------------------------------

def publish_github(args, dry_run: bool) -> str:
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token and not dry_run:
        raise SystemExit("error: GITHUB_TOKEN is not set")

    user = args.github_user
    if not user and not dry_run:
        me = request(f"{GITHUB_API}/user", token)
        user = me["login"]
        print(f"  authenticated as {user}")

    print(f"\n2. GitHub repository {user}/{REPO_NAME}")
    repo = request(
        f"{GITHUB_API}/user/repos", token, method="POST",
        payload={"name": REPO_NAME, "description": DESCRIPTION, "private": args.private,
                 "has_issues": True, "has_wiki": False, "has_projects": False},
        dry_run=dry_run, api="github",
    )
    clone_url = repo.get("html_url", f"https://github.com/{user}/{REPO_NAME}")
    print(f"    -> {clone_url}")

    remote = f"https://github.com/{user}/{REPO_NAME}.git"
    if not dry_run:
        existing = subprocess.run(["git", "remote"], cwd=ROOT, capture_output=True, text=True).stdout
        if "origin" in existing.split():
            git("remote", "set-url", "origin", remote)
        else:
            git("remote", "add", "origin", remote)

    branch = git("rev-parse", "--abbrev-ref", "HEAD", dry_run=dry_run) or "main"
    git("push", "-u", "origin", branch, dry_run=dry_run)
    print(f"    pushed {branch}")

    for topic in TOPICS:
        request(f"{GITHUB_API}/repos/{user}/{REPO_NAME}/topics", token, method="PUT",
                payload={"names": TOPICS}, dry_run=dry_run, api="github")
        break  # one call sets all topics

    return clone_url


def publish_vercel(args, dry_run: bool) -> str:
    token = os.environ.get("VERCEL_TOKEN", "")
    if not token and not dry_run:
        raise SystemExit("error: VERCEL_TOKEN is not set")

    print("\n3. Vercel project + deployment")
    project = request(
        f"{VERCEL_API}/v11/projects", token, method="POST",
        payload={"name": REPO_NAME, "framework": None, "publicSource": not args.private},
        dry_run=dry_run, api="vercel",
    )
    project_id = project.get("id", "<project-id>")
    print(f"    project id: {project_id}")

    # Deploy the current directory. The CLI is used rather than the raw API
    # because file upload requires hashing every file; the CLI does it correctly.
    if dry_run:
        print(f"    [dry-run] vercel deploy --prod --yes --token=$VERCEL_TOKEN --name {REPO_NAME}")
        return "https://<deployment>.vercel.app"

    vercel = _which("vercel") or _npx_vercel()
    if not vercel:
        raise SystemExit(
            "error: the Vercel CLI is not available.\n"
            "       Install it with `npm i -g vercel`, or deploy from the Vercel dashboard:\n"
            "       import the GitHub repo and set the framework preset to 'Other'."
        )

    cmd = vercel + ["deploy", "--prod", "--yes", "--token", token, "--name", REPO_NAME]
    if args.vercel_scope:
        cmd += ["--scope", args.vercel_scope]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"error: vercel deploy failed\n{result.stdout[-800:]}\n{result.stderr[-800:]}")
    url = result.stdout.strip().splitlines()[-1].strip()
    print(f"    -> {url}")
    return url


def _which(name: str) -> list | None:
    from shutil import which
    path = which(name)
    return [path] if path else None


def _npx_vercel() -> list | None:
    from shutil import which
    if which("npx"):
        return ["npx", "--yes", "vercel"]
    return None


# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-only", action="store_true", help="validate offline, no network")
    mode.add_argument("--dry-run", action="store_true", help="print requests, send nothing")
    mode.add_argument("--run", action="store_true", help="create repo and deploy")
    parser.add_argument("--github-user", help="GitHub username or org (defaults to the token owner)")
    parser.add_argument("--vercel-scope", help="Vercel team slug, if deploying to a team")
    parser.add_argument("--private", action="store_true", help="create a private GitHub repo")
    parser.add_argument("--skip-vercel", action="store_true", help="GitHub only")
    args = parser.parse_args()

    print("1. Validating the project")
    problems = validate()
    if problems:
        print("\nNot ready to publish:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("    ok  files, zip fidelity, vercel.json, .vercelignore, clean tree")

    if args.check_only:
        print("\nReady. Nothing was sent. Re-run with --dry-run to see the requests.")
        return 0

    dry_run = args.dry_run
    repo_url = publish_github(args, dry_run)
    deploy_url = "" if args.skip_vercel else publish_vercel(args, dry_run)

    print("\nDone." if not dry_run else "\nDry run complete. Nothing was created.")
    if not dry_run:
        print(f"  repo:      {repo_url}")
        if deploy_url:
            print(f"  live site: {deploy_url}")
        print("\nNext: set the real origin in index.html (canonical, og:url, og:image)")
        print("      — see DEPLOY.md step 3 — then re-run bash scripts/check_all.sh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
