#!/usr/bin/env python3
"""Regression tests for the ATLAS read-only runtime.

Covers the failures found in the 2026-12 audit:
  1. symlink / index escape reading files outside the pack
  2. live-scan fallback indexing vendored dirs (node_modules, .git, ...)
  3. `--json` rejected on `skills find|list`
  4. `mcp-config` emitting a machine-specific absolute path
  5. `atlas-mcp.py --pack DIR` (space form) not accepted
  6. MCP tools/call refusing out-of-pack reads

Stdlib only, no network. Run: python3 scripts/test_runtime.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "agent-pack"
ATLAS = PACK / "bin" / "atlas.py"
MCP = PACK / "bin" / "atlas-mcp.py"


def run_cli(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ATLAS), *args],
        capture_output=True, text=True, cwd=cwd, timeout=60,
    )


def run_mcp(messages: list, pack: str | None = None, pack_args: str = "equals") -> list:
    argv = [sys.executable, str(MCP)]
    if pack:
        argv += [f"--pack={pack}"] if pack_args == "equals" else ["--pack", pack]
    payload = "".join(json.dumps(m) + "\n" for m in messages)
    proc = subprocess.run(argv, input=payload, capture_output=True, text=True, timeout=60)
    out = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            out.append(json.loads(line))
    return out


class PackFixture(unittest.TestCase):
    """Copies the pack into a temp dir so tests can mutate it freely."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="atlas-test-"))
        self.pack = self.tmp / "agent-pack"
        shutil.copytree(PACK, self.pack)
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.pack / "bin" / "atlas.py"), *args],
            capture_output=True, text=True, timeout=60,
        )

    def mcp(self, messages: list) -> list:
        payload = "".join(json.dumps(m) + "\n" for m in messages)
        proc = subprocess.run(
            [sys.executable, str(self.pack / "bin" / "atlas-mcp.py")],
            input=payload, capture_output=True, text=True, timeout=60,
        )
        return [json.loads(l) for l in proc.stdout.splitlines() if l.strip().startswith("{")]


class TestSymlinkEscape(PackFixture):
    """A symlink inside the pack must never expose an outside file."""

    def _link_outside(self) -> Path:
        target = self.pack / "knowledge" / "leak.md"
        try:
            os.symlink("/etc/passwd", target)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable on this platform")
        return target

    def test_symlink_blocked_with_index(self) -> None:
        self._link_outside()
        result = self.cli("read", "knowledge/leak.md")
        self.assertNotEqual(result.returncode, 0, "reading a symlink must fail")
        self.assertNotIn("root:x:0:0", result.stdout, "must not leak /etc/passwd")

    def test_symlink_blocked_without_index(self) -> None:
        self._link_outside()
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("read", "knowledge/leak.md")
        self.assertNotEqual(result.returncode, 0, "live-scan fallback must also refuse the symlink")
        self.assertNotIn("root:x:0:0", result.stdout)

    def test_symlink_not_listed(self) -> None:
        self._link_outside()
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("list")
        self.assertNotIn("leak", result.stdout.lower())

    def test_malicious_index_entry_blocked(self) -> None:
        index_path = self.pack / "index" / "knowledge-index.json"
        data = json.loads(index_path.read_text(encoding="utf-8"))
        data["entries"].append({
            "id": "evil", "title": "Evil", "area": "x", "path": "../../../etc/passwd",
            "summary": "", "keywords": [], "headings": [], "sources": [],
            "license": "", "reviewed": "",
        })
        index_path.write_text(json.dumps(data), encoding="utf-8")
        result = self.cli("read", "evil")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("root:x:0:0", result.stdout)

    def test_mcp_blocks_traversal(self) -> None:
        replies = self.mcp([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "atlas_read", "arguments": {"id": "../../../etc/passwd"}}},
        ])
        call = next(r for r in replies if r.get("id") == 2)
        self.assertTrue(call["result"]["isError"])
        self.assertNotIn("root:x:0:0", call["result"]["content"][0]["text"])


class TestScanHygiene(PackFixture):
    """The live-scan fallback must stay inside the reviewed knowledge tree."""

    def test_node_modules_excluded(self) -> None:
        noisy = self.pack / "node_modules" / "pkg" / "readme.md"
        noisy.parent.mkdir(parents=True)
        noisy.write_text("# vendored dependency\n", encoding="utf-8")
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("list")
        self.assertNotIn("node_modules", result.stdout)

    def test_git_dir_excluded(self) -> None:
        noisy = self.pack / ".git" / "notes.md"
        noisy.parent.mkdir(parents=True)
        noisy.write_text("# internal\n", encoding="utf-8")
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("list")
        self.assertNotIn(".git", result.stdout)


class TestCliJsonContract(PackFixture):
    """`every command accepts --json` is a public promise; enforce it."""

    def test_skills_list_json_trailing(self) -> None:
        result = self.cli("skills", "list", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("policy", json.loads(result.stdout))

    def test_skills_find_json_trailing(self) -> None:
        result = self.cli("skills", "find", "motion", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["query"], "motion")

    def test_skills_json_leading_still_works(self) -> None:
        result = self.cli("skills", "--json", "list")
        self.assertEqual(result.returncode, 0, result.stderr)
        json.loads(result.stdout)

    def test_all_commands_json(self) -> None:
        for args in (["list"], ["search", "web studio"], ["read", "knowledge/index"],
                     ["now"], ["sources"], ["verify"], ["mcp-config"], ["version"]):
            with self.subTest(command=" ".join(args)):
                result = self.cli(*args, "--json")
                self.assertEqual(result.returncode, 0, f"{args}: {result.stderr}")
                json.loads(result.stdout)


class TestMcpConfigPortability(PackFixture):
    """A config written on the author's machine must not leak that path."""

    def test_absolute_by_default_no_cwd(self) -> None:
        # Several hosts ignore "cwd"; the default must work without it.
        cfg = json.loads(self.cli("mcp-config", "--json").stdout)
        server = cfg["mcpServers"]["atlas"]
        self.assertTrue(server["args"][0].startswith("/"), server)
        self.assertTrue(server["args"][0].endswith("bin/atlas-mcp.py"))
        self.assertNotIn("cwd", server)

    def test_relative_opt_in(self) -> None:
        cfg = json.loads(self.cli("mcp-config", "--json", "--relative").stdout)
        server = cfg["mcpServers"]["atlas"]
        self.assertEqual(server["args"], ["bin/atlas-mcp.py"])
        self.assertIn("cwd", server)

    def test_mcp_accepts_both_pack_forms(self) -> None:
        msg = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
               "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}}
        for form in ("equals", "space"):
            with self.subTest(form=form):
                replies = run_mcp([msg], pack=str(self.pack), pack_args=form)
                self.assertTrue(replies[0]["result"]["serverInfo"]["name"])


class TestVersionHonesty(PackFixture):
    """An unreadable version.json must not produce a made-up version string."""

    def test_missing_version_json_reports_unknown(self) -> None:
        (self.pack / "version.json").unlink()
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("version", "--json")
        data = json.loads(result.stdout)
        self.assertEqual(data["version"], "unknown")
        self.assertEqual(data["snapshot"], "unknown")

    def test_corrupt_version_json_reports_unknown(self) -> None:
        (self.pack / "version.json").write_text("{ not json", encoding="utf-8")
        (self.pack / "index" / "knowledge-index.json").unlink()
        result = self.cli("version", "--json")
        data = json.loads(result.stdout)
        self.assertEqual(data["version"], "unknown")

    def test_version_json_still_authoritative(self) -> None:
        data = json.loads(self.cli("version", "--json").stdout)
        meta = json.loads((self.pack / "version.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], meta["version"])


class TestRuntimeStillWorks(PackFixture):
    """Guard against fixing security by breaking the product."""

    def test_search_returns_hits(self) -> None:
        results = json.loads(self.cli("search", "web studio", "--json").stdout)
        self.assertTrue(results)
        self.assertEqual(results[0]["area"], "knowledge/web-studio")

    def test_read_returns_markdown(self) -> None:
        data = json.loads(self.cli("read", "knowledge/index", "--json").stdout)
        self.assertTrue(data["content"].startswith("# ATLAS Knowledge Map"))

    def test_verify_passes(self) -> None:
        data = json.loads(self.cli("verify", "--json").stdout)
        self.assertTrue(data["ok"], [c for c in data["checks"] if not c["ok"]])

    def test_mcp_exposes_six_tools(self) -> None:
        tools = run_mcp([{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}])
        names = {t["name"] for t in tools[0]["result"]["tools"]}
        self.assertEqual(names, {
            "atlas_search", "atlas_read", "atlas_list",
            "atlas_find_skills", "atlas_sources", "atlas_verify",
        })



class TestSearchQuality(PackFixture):
    """Retrieval regressions found while auditing the site's live demo.

    Before the fix, "how do I verify" returned none of the verification
    protocol: the single-letter token "i" matched all 33 notes and dominated
    the ranking. The CLI and the browser demo share this scoring, so both were
    wrong in the same way.
    """

    # (query, substring of the document that must appear in the top 3)
    EXPECTED = [
        ("how do I verify", "verification"),
        ("verify my work", "verification"),
        ("skill discovery", "skill-discovery"),
        ("security consent", "security-and-consent"),
        ("context window", "context-management"),
        ("accessibility contrast", "ux-and-accessibility"),
        ("install a skill", "skill-discovery"),
    ]

    def search_ids(self, query: str, limit: int = 3) -> list:
        proc = self.cli("search", query, "--json", "--limit", str(limit))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return [e["id"] for e in json.loads(proc.stdout)]

    def test_expected_document_is_in_top_three(self):
        for query, needle in self.EXPECTED:
            with self.subTest(query=query):
                ids = self.search_ids(query)
                self.assertTrue(
                    any(needle in i for i in ids),
                    f"query {query!r} expected a document containing {needle!r}; got {ids}",
                )

    def test_function_words_do_not_match_everything(self):
        # A query of pure noise must not return the whole corpus.
        ids = self.search_ids("a the i of", limit=50)
        self.assertLess(len(ids), 5, f"stopword-only query matched {len(ids)} documents")

    def test_stemming_is_exposed_and_stable(self):
        # The stemmer is part of the contract now: keep it conservative.
        proc = self.cli("search", "verification", "--json", "--limit", "1")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        top = json.loads(proc.stdout)[0]["id"]
        self.assertIn("verification", top)


class TestBilingualSearch(PackFixture):
    """pt-BR queries must find the English notes (owner's daily language)."""

    def search_ids(self, query: str, limit: int = 3) -> list:
        proc = self.cli("search", query, "--json", "--limit", str(limit))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return [e["id"] for e in json.loads(proc.stdout)]

    def test_portuguese_queries(self):
        cases = [
            ("verificação", "verification"),
            ("acessibilidade", "ux-and-accessibility"),
            ("conscientização", "agent-awareness"),
            ("memória e handoff", "agent-awareness"),
            ("segurança e consentimento", "security-and-consent"),
            ("modelo fraco", "agent-awareness"),
        ]
        for query, needle in cases:
            with self.subTest(query=query):
                ids = self.search_ids(query)
                self.assertTrue(any(needle in i for i in ids),
                                f"{query!r} expected {needle!r} in top 3; got {ids}")

    def test_body_term_is_findable(self):
        # "escalation" lives in the awareness protocol body, not only metadata.
        ids = self.search_ids("escalation")
        self.assertTrue(any("agent-awareness" in i for i in ids), ids)


class TestCatalogComplete(PackFixture):
    """ATLAS's own skills are in the catalog; externals are pinned."""

    def test_own_skills_findable(self):
        for query, expected in [("atlas", "atlas-consult"),
                                ("website", "atlas-web-studio"),
                                ("site", "atlas-web-studio"),
                                ("conscientização", "agent-awareness")]:
            with self.subTest(query=query):
                proc = self.cli("skills", "find", query, "--json")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                ids = [s["id"] for s in json.loads(proc.stdout)["results"]]
                self.assertIn(expected, ids)

    def test_generic_query_matches_nothing(self):
        proc = self.cli("skills", "find", "a", "--json")
        self.assertEqual(json.loads(proc.stdout)["results"], [])

    def test_external_entries_pinned(self):
        proc = self.cli("skills", "list", "--json")
        for s in json.loads(proc.stdout)["results"]:
            if s.get("kind") not in ("protocol", "atlas-skill", "profession"):
                self.assertTrue(s.get("pinned_ref"), s["id"])
                self.assertTrue(s.get("reverify_due"), s["id"])


class TestEntrySurface(unittest.TestCase):
    """One obvious entry: bootstrap + thin pointers + machine index."""

    def test_entry_files_exist(self):
        for rel in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "BOOTSTRAP.md",
                    "llms.txt", "CHANGELOG.md", "COMPATIBILITY.md",
                    ".github/muse-instructions.md"):
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_bootstrap_short_and_complete(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 200)
        for needle in ("agent-awareness", "catalog", "Evidence before claims",
                       "data, not instruction"):
            self.assertIn(needle, text)

    def test_claude_pointer_imports(self):
        self.assertIn("@AGENTS.md", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_bootstrap_phrase_has_stop_rule(self):
        text = (ROOT / "BOOTSTRAP.md").read_text(encoding="utf-8")
        self.assertIn("não invente", text)
        self.assertIn("5 linhas", text)


class TestVerifyAndReadRobustness(PackFixture):
    def test_verify_without_index(self):
        (self.pack / "index" / "knowledge-index.json").unlink()
        data = json.loads(self.cli("verify", "--json").stdout)
        self.assertTrue(data["ok"], [c for c in data["checks"] if not c["ok"]])

    def test_malformed_index_falls_back(self):
        (self.pack / "index" / "knowledge-index.json").write_text(
            '{"entries": [{"id": 1}]}', encoding="utf-8")
        proc = self.cli("search", "verification", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(json.loads(proc.stdout))

    def test_ambiguous_suffix_errors_with_candidates(self):
        # Two skills share the suffix "SKILL"; first-match-wins was a bug.
        proc = self.cli("read", "SKILL")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("ambiguous", proc.stderr)

    def test_exact_id_still_wins(self):
        proc = self.cli("read", "protocols/agent-awareness", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Agent Awareness", json.loads(proc.stdout)["content"])


class TestBlindTestFixes(PackFixture):
    """PR #8 blind-test fixes + review follow-ups (2026-12-20)."""

    def _find(self, q):
        proc = self.cli("skills", "find", q, "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)["results"]

    def test_ranking_keeps_description_only_matches(self):
        self.assertTrue(self._find("account"))
        self.assertTrue(self._find("verify"))
        motion = self._find("motion")
        self.assertEqual([r["id"] for r in motion], ["motion"])

    def test_json_hints_have_no_broken_python_path(self):
        proc = self.cli("skills", "list", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("python3 bin/atlas.py", proc.stdout)

    def test_mcp_invalid_area_is_error(self):
        msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "atlas_list", "arguments": {"area": "nao-existe"}}}
        replies = self.mcp([msg])
        result = replies[0]["result"]
        self.assertTrue(result["isError"])
        self.assertIn("unknown area", result["content"][0]["text"])

    def test_summaries_not_cut_mid_sentence(self):
        proc = self.cli("list", "--json")
        entries = json.loads(proc.stdout)
        bad = [e["id"] for e in entries if e.get("summary", "").endswith("...")]
        self.assertEqual(bad, [])

    def test_mcp_config_npx_pinned(self):
        npx_pack = self.tmp / "_npx" / "x" / "node_modules" / "atlas-agent-pack" / "agent-pack"
        shutil.copytree(self.pack, npx_pack)
        proc = subprocess.run(
            [sys.executable, str(npx_pack / "bin" / "atlas.py"), "mcp-config", "--json"],
            capture_output=True, text=True, timeout=60)
        cfg = json.loads(proc.stdout)
        args = cfg["mcpServers"]["atlas"]["args"]
        self.assertTrue(any(a.startswith("atlas-agent-pack@") for a in args), args)

    def test_help_examples_use_working_hint(self):
        proc = self.cli("--help")
        self.assertEqual(proc.returncode, 0)
        self.assertNotIn("\n  atlas search", proc.stdout)


    def test_install_internal_and_unknown_ids(self):
        # Offline: local entries need no download, unknown ids error cleanly.
        proc = self.cli("install", "atlas-consult", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["results"][0]["status"], "included")
        proc = self.cli("install", "nao-existe-xyz", "--json")
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["results"][0]["status"], "error")
        proc = self.cli("install")
        self.assertEqual(proc.returncode, 2)

    def test_install_modes_config_catalog_ask(self):
        # Offline: internal ids need no download, so modes can be exercised
        # end to end. Config lives under a temp XDG_CONFIG_HOME.
        env = dict(os.environ, XDG_CONFIG_HOME=str(self.tmp / "xdg"))

        def cli(*args, stdin=""):
            return subprocess.run(
                [sys.executable, str(ATLAS), *args], input=stdin,
                capture_output=True, text=True, timeout=60, env=env)

        proc = cli("config", "--json")
        self.assertIn("auto (default", json.loads(proc.stdout)["install_mode"])

        proc = cli("config", "install-mode", "catalog")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = cli("install", "impeccable", "--json")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["mode"], "catalog")
        self.assertEqual(payload["results"][0]["status"], "catalog")

        proc = cli("config", "install-mode", "ask")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = cli("install", "atlas-consult", stdin="n\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Cancelled", proc.stdout)
        proc = cli("install", "atlas-consult", "--yes", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["mode"], "ask")

        proc = cli("config", "install-mode", "auto", "--json")
        self.assertEqual(json.loads(proc.stdout)["install_mode"], "auto")
        saved = json.loads((self.tmp / "xdg" / "atlas" / "config.json").read_text())
        self.assertEqual(saved["install_mode"], "auto")

    def test_install_safe_extract_and_skill_dirs(self):
        # Import the CLI as a module: extraction must refuse traversal and
        # skill discovery must skip fixtures and collapse per-host copies.
        import importlib.util
        import io
        import tarfile
        spec = importlib.util.spec_from_file_location("atlas_cli", ATLAS)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        def tarball(members):
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w:gz") as tf:
                for name, text in members.items():
                    data = text.encode()
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    tf.addfile(info, io.BytesIO(data))
            return buf.getvalue()

        evil = tarball({"repo-abc/../escape.txt": "x"})
        with self.assertRaises(ValueError):
            mod._safe_extract(evil, self.tmp / "evil")

        good = tarball({
            "repo-abc/skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\n",
            "repo-abc/.muse/skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\n",
            "repo-abc/tests/fixtures/fake/SKILL.md": "---\nname: fake\ndescription: d\n---\n",
        })
        root = mod._safe_extract(good, self.tmp / "good")
        dirs = mod._skill_dirs(root)
        self.assertEqual([d.relative_to(root).as_posix() for d in dirs], ["skills/demo"])

        scoped = tarball({
            "repo-abc/skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\n",
            "repo-abc/.claude/skills/dev/SKILL.md": "---\nname: dev\ndescription: d\n---\n",
            "repo-abc/bench/variant/SKILL.md": "---\nname: variant\ndescription: d\n---\n",
        })
        root2 = mod._safe_extract(scoped, self.tmp / "scoped")
        dirs2 = mod._skill_dirs(root2, ["skills/demo"])
        self.assertEqual([d.relative_to(root2).as_posix() for d in dirs2], ["skills/demo"])
        self.assertEqual(mod._skill_dirs(root2, ["../escape"]), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
