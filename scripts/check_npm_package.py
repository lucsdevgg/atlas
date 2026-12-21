#!/usr/bin/env python3
"""Validate the npm package manifest and a real npm tarball of ATLAS.

The check builds the tarball with `npm pack` into a temp directory, inspects
the packed file list (required pack files present; caches/zip/git absent), and
smoke-tests the Node wrappers from the extracted tarball: CLI output, Unicode
arguments, exit-code propagation, missing-Python error, and the MCP stdio
handshake. Node/npm are only needed for this check; when they are missing the
check skips with a clear line, like the optional browser step.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
PACKAGE_JSON = ROOT / "package.json"


def load_version() -> str:
    data = json.loads((PACK / "version.json").read_text(encoding="utf-8"))
    return data["version"]


class PackageCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("npm") is None or shutil.which("node") is None:
            raise unittest.SkipTest("npm/node not found — npm package checks skipped")
        cls.tmp = Path(tempfile.mkdtemp(prefix="atlas-npm-check-"))
        cls.addClassCleanup(shutil.rmtree, str(cls.tmp), True)
        result = subprocess.run(
            ["npm", "pack", "--json", "--pack-destination", str(cls.tmp)],
            cwd=str(ROOT), capture_output=True, text=True, timeout=180,
        )
        if result.returncode != 0:
            raise AssertionError(
                "npm pack failed:\n" + (result.stderr or result.stdout)[-1500:]
            )
        tarballs = sorted(cls.tmp.glob("*.tgz"))
        if len(tarballs) != 1:
            raise AssertionError(f"expected one tarball, found {tarballs}")
        cls.tarball = tarballs[0]
        cls.extract_dir = cls.tmp / "extract"
        with tarfile.open(str(cls.tarball), "r:gz") as tar:
            cls.members = tar.getnames()
            tar.extractall(path=str(cls.extract_dir))
        cls.pkg = cls.extract_dir / "package"

    def run_pkg_node(self, script: str, args=(), env=None, input_text=None):
        full_env = os.environ.copy()
        if env:
            full_env.update(env)
        return subprocess.run(
            ["node", str(self.pkg / script), *args],
            input=input_text, capture_output=True, text=True,
            env=full_env, cwd=str(self.pkg), timeout=60,
        )

    def test_manifest(self) -> None:
        self.assertTrue(PACKAGE_JSON.is_file(), "package.json missing")
        manifest = json.loads(PACKAGE_JSON.read_text(encoding="utf-8"))
        self.assertEqual(manifest.get("name"), "atlas-agent-pack")
        self.assertEqual(manifest.get("version"), load_version())
        self.assertEqual(manifest.get("license"), "CC-BY-4.0")
        self.assertEqual(manifest.get("author"), "Lucas Gabriel (lucsdevgg)")
        self.assertEqual(manifest.get("homepage"), "https://atlas-lg.vercel.app")
        self.assertEqual(
            manifest.get("repository", {}).get("url"),
            "git+https://github.com/lucsdevgg/atlas.git",
        )
        self.assertEqual(manifest.get("bin", {}).get("atlas"), "bin/atlas.js")
        self.assertEqual(manifest.get("bin", {}).get("atlas-agent-pack"), "bin/atlas.js")
        self.assertEqual(manifest.get("bin", {}).get("atlas-mcp"), "bin/atlas-mcp.js")
        for rel in manifest.get("bin", {}).values():
            self.assertTrue((ROOT / rel).is_file(), f"missing bin file: {rel}")
        files = manifest.get("files", [])
        self.assertIn("bin/", files)
        self.assertIn("agent-pack/", files)
        self.assertEqual(manifest.get("engines", {}).get("node"), ">=18")
        self.assertEqual(manifest.get("publishConfig", {}).get("access"), "public")

    def test_tarball_contents(self) -> None:
        expected = {
            "package/package.json",
            "package/agent-pack/version.json",
            "package/agent-pack/bin/atlas.py",
            "package/agent-pack/bin/atlas-mcp.py",
            "package/agent-pack/.agents/skills/atlas-consult/SKILL.md",
            "package/bin/atlas.js",
            "package/bin/atlas-mcp.js",
            "package/bin/run-python.js",
            "package/NOTICE.md",
        }
        missing = sorted(expected - set(self.members))
        self.assertFalse(missing, f"missing from tarball: {missing}")
        forbidden = [
            name for name in self.members
            if "__pycache__" in name
            or name.endswith(".pyc")
            or name.endswith("agent-pack.zip")
            or "/.git/" in name
            or any(name.startswith("package/" + prefix)
                   for prefix in ("scripts/", "site/", "docs/", "read/"))
        ]
        self.assertFalse(forbidden, f"forbidden files in tarball: {forbidden}")

    def test_cli_smoke(self) -> None:
        version = load_version()
        result = self.run_pkg_node("bin/atlas.js", ["version", "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout).get("version"), version)

        result = self.run_pkg_node("bin/atlas.js", ["search", "skill discovery", "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIsInstance(payload, list)
        self.assertTrue(payload, "search returned no results")

        result = self.run_pkg_node("bin/atlas.js", ["search", "verificação", "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        unicode_hits = json.loads(result.stdout)
        self.assertIsInstance(unicode_hits, list)
        self.assertTrue(unicode_hits, "unicode search returned no results")
        self.assertIn("protocols/verification-and-evals",
                      [hit.get("id") for hit in unicode_hits])

        result = self.run_pkg_node("bin/atlas.js", ["verify", "--json"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout).get("ok"))

    def test_exit_code_propagates(self) -> None:
        result = self.run_pkg_node("bin/atlas.js", ["not-a-command"])
        self.assertEqual(result.returncode, 2)

    def test_cache_hygiene(self) -> None:
        copy = self.tmp / "hygiene"
        shutil.copytree(
            str(ROOT), str(copy),
            ignore=shutil.ignore_patterns(
                ".git", "node_modules", ".superpowers", "agent-pack.zip",
                "*.tgz", "__pycache__", "*.pyc",
            ),
        )
        for relative in (
            "bin/__pycache__/x.pyc",
            "bin/loose.pyc",
            "agent-pack/bin/__pycache__/atlas.cpython-312.pyc",
            "agent-pack/knowledge/__pycache__/note.pyc",
        ):
            target = copy / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"cache")
        out_dir = self.tmp / "hygiene-pack"
        out_dir.mkdir()
        result = subprocess.run(
            ["npm", "pack", "--json", "--pack-destination", str(out_dir)],
            cwd=str(copy), capture_output=True, text=True, timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-1000:])
        hygiene_tarballs = sorted(out_dir.glob("*.tgz"))
        self.assertEqual(len(hygiene_tarballs), 1)
        with tarfile.open(str(hygiene_tarballs[0]), "r:gz") as tar:
            names = tar.getnames()
        leaked = [name for name in names if "__pycache__" in name or name.endswith(".pyc")]
        self.assertFalse(leaked, f"cache leaked into tarball: {leaked}")
        self.assertIn("package/bin/atlas.js", names)

    def test_package_name_bin(self) -> None:
        manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest.get("bin", {}).get("atlas-agent-pack"), "bin/atlas.js")
        prefix = self.tmp / "prefix"
        result = subprocess.run(
            ["npm", "install", "--prefix", str(prefix), "--no-save", "--ignore-scripts",
             "--no-audit", "--no-fund", str(self.tarball)],
            cwd=str(self.tmp), capture_output=True, text=True, timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-1000:])
        shim = prefix / "node_modules" / ".bin" / "atlas-agent-pack"
        self.assertTrue(shim.exists(), f"missing bin shim for atlas-agent-pack: {shim}")
        run = subprocess.run([str(shim), "version", "--json"], capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout).get("version"), load_version())

    def test_missing_python(self) -> None:
        result = self.run_pkg_node(
            "bin/atlas.js", ["version"], env={"ATLAS_PYTHON": "atlas-no-such-python"}
        )
        self.assertEqual(result.returncode, 127, result.stderr)
        self.assertIn("ATLAS_PYTHON", result.stderr)

    def test_mcp_handshake(self) -> None:
        messages = [
            {
                "jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05", "capabilities": {},
                    "clientInfo": {"name": "check", "version": "0"},
                },
            },
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        ]
        payload = "".join(json.dumps(message) + "\n" for message in messages)
        result = self.run_pkg_node("bin/atlas-mcp.js", input_text=payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        replies = {}
        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("{"):
                reply = json.loads(line)
                replies[reply.get("id")] = reply
        self.assertIn(1, replies)
        self.assertIn(2, replies)
        tools = [tool.get("name") for tool in replies[2]["result"]["tools"]]
        self.assertIn("atlas_search", tools)
        self.assertIn("atlas_read", tools)


if __name__ == "__main__":
    if shutil.which("npm") is None or shutil.which("node") is None:
        print("SKIP: npm/node not found — npm package checks not run")
        sys.exit(0)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PackageCheck)
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    if not outcome.wasSuccessful():
        sys.exit(1)
    print("npm package checks passed")
    sys.exit(0)
