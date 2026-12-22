#!/usr/bin/env python3
"""Minimal read-only MCP server (stdio) for the ATLAS agent pack.

Speaks JSON-RPC 2.0, newline-delimited, on stdin/stdout — the stdio
transport described by the MCP specification. Python 3.8+ stdlib only;
no dependencies, no network, no writes. It exposes the pack's local
knowledge index as read-only tools so an MCP-capable agent can query
ATLAS from inside its own runtime:

    atlas_search, atlas_read, atlas_list,
    atlas_find_skills, atlas_sources, atlas_verify

Scope honesty: this is a minimal server implementing the core methods
(initialize, ping, tools/list, tools/call). It does not provide
resources, prompts, sampling, or server->client requests. Hosts that
require those should use bin/atlas.py or the Markdown files directly.
ATLAS is not a chatbot: these tools retrieve pack content; the agent
decides what to do with it.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas  # noqa: E402  (same directory)

PROTOCOL_VERSIONS = ["2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"]
SERVER_INFO = {"name": "atlas-local", "version": atlas.PACK_VERSION}
INSTRUCTIONS = (
    "Read-only local ATLAS knowledge server. Tools search and read the ATLAS pack files on this machine. "
    "It does not answer questions by itself, install anything, execute code, or send data anywhere. "
    f"Knowledge snapshot: {atlas.SNAPSHOT_DATE}; for volatile facts, verify against the live sources "
    "returned by atlas_sources and record the checked date."
)

TOOLS = [
    {
        "name": "atlas_search",
        "description": "Ranked search over the ATLAS pack's local knowledge index. Returns entry ids, paths, summaries, and sources.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search terms, e.g. 'skill discovery' or 'verification evals'."},
                "limit": {"type": "integer", "description": "Max results (default 8).", "default": 8},
                "area": {"type": "string", "description": "Optional area filter, e.g. 'protocol', 'knowledge/agent-systems'."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "atlas_read",
        "description": "Print the full Markdown of one pack entry by id or path suffix (as returned by atlas_search/atlas_list).",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "Entry id or path, e.g. 'protocols/skill-discovery'."}},
            "required": ["id"],
        },
    },
    {
        "name": "atlas_list",
        "description": "List indexed pack entries, optionally filtered by area.",
        "inputSchema": {
            "type": "object",
            "properties": {"area": {"type": "string", "description": "Optional area filter."}},
        },
    },
    {
        "name": "atlas_find_skills",
        "description": "Search the vetted external-skill catalog (source, license status, risk, install hint). Read-only search; install entries with the `atlas install <id>` CLI command at the audited pinned ref.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Capability query, e.g. 'accessibility audit react'."}},
            "required": ["query"],
        },
    },
    {
        "name": "atlas_sources",
        "description": "List registered external sources with URLs, type, access date, and limits. Use these to verify volatile facts live.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "atlas_verify",
        "description": "Structural self-check of the pack (required files, index integrity, catalog fields, script compilation).",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


class UnknownMethod(Exception):
    pass


def log(message: str):
    print(f"[atlas-mcp] {message}", file=sys.stderr, flush=True)


def call_tool(pack: Path, name: str, arguments: dict):
    if name == "atlas_search":
        return atlas.api_search(pack, str(arguments.get("query", "")), limit=int(arguments.get("limit", 8)), area=arguments.get("area"))
    if name == "atlas_read":
        return atlas.api_read(pack, str(arguments.get("id", "")))
    if name == "atlas_list":
        return atlas.api_list(pack, arguments.get("area"))
    if name == "atlas_find_skills":
        return atlas.api_find_skills(pack, str(arguments.get("query", "")))
    if name == "atlas_sources":
        return atlas.api_sources(pack)
    if name == "atlas_verify":
        return atlas.api_verify(pack)
    raise UnknownMethod(name)


def tool_text(name: str, result) -> str:
    if name == "atlas_read" and isinstance(result, dict) and "content" in result:
        return result["content"]
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle(pack: Path, method: str, params: dict):
    if method == "initialize":
        requested = params.get("protocolVersion")
        chosen = requested if requested in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[-1]
        return {
            "protocolVersion": chosen,
            "capabilities": {"tools": {"listChanged": False}, "resources": {}, "prompts": {}},
            "serverInfo": SERVER_INFO,
            "instructions": INSTRUCTIONS,
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            result = call_tool(pack, name, arguments)
        except UnknownMethod:
            return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}
        except KeyError as exc:
            return {"content": [{"type": "text", "text": f"Not found: {exc}"}], "isError": True}
        except Exception as exc:  # surface as tool error, keep server alive
            log(f"tool error {name}: {exc}")
            return {"content": [{"type": "text", "text": f"Tool error: {exc}"}], "isError": True}
        return {"content": [{"type": "text", "text": tool_text(name, result)}], "isError": False}
    if method == "resources/list":
        return {"resources": []}
    if method == "prompts/list":
        return {"prompts": []}
    raise UnknownMethod(method)


def write(message: dict):
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> int:
    pack = atlas.default_pack()
    # Accept both `--pack=DIR` and `--pack DIR`, matching bin/atlas.py so a
    # host config written for one form works for the other.
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg.startswith("--pack="):
            pack = Path(arg.split("=", 1)[1]).resolve()
        elif arg == "--pack" and i + 1 < len(argv):
            i += 1
            pack = Path(argv[i]).resolve()
        i += 1
    log(f"starting · pack={pack} · python={sys.version.split()[0]} · read-only stdio MCP")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            write({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        if not isinstance(msg, dict):
            continue
        method = msg.get("method")
        msg_id = msg.get("id")
        if method is None or msg_id is None:
            continue  # notifications and server->client responses: nothing to do
        try:
            result = handle(pack, method, msg.get("params") or {})
            write({"jsonrpc": "2.0", "id": msg_id, "result": result})
        except UnknownMethod as exc:
            write({"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {exc}"}})
        except Exception as exc:
            log(f"handler error {method}: {exc}")
            write({"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": f"Internal error: {exc}"}})
    log("stdin closed; exiting")
    return 0


if __name__ == "__main__":
    sys.exit(main())
