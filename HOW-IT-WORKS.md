# How ATLAS works

A plain description of the mechanism, with no marketing. If something here is
unverified, it says so.

---

## The short version

ATLAS is **three files and a script**:

1. Markdown notes, one per topic.
2. An index of those notes (`index/knowledge-index.json`), generated from them.
3. A catalog of skills (`catalog/skills.json`), with license status per entry.
4. `bin/atlas.py`, a command-line program that searches and prints
   those files, and installs catalog skills on request.

The pack itself has no model, no server, and no database. The only network
call the pack makes is `atlas install`, which downloads a skill from GitHub
at its pinned ref. Separately, the website hosts one stateless serverless
endpoint, `GET /api/now`, a live clock for web agents; it stores nothing
and is not part of the pack. An agent that
can run a shell command can use it; an agent that cannot gets nothing from the
runtime (but can still read the Markdown).

---

## What actually happens during a task

Say a user asks an agent: *"add accessible error messages to the signup form"*.

```
1. The agent reads the skill (SKILL.md), which says: decide if ATLAS is worth
   consulting at all. For a trivial edit, it isn't.

2. If it is, the agent runs:  atlas.py search "accessible error message"
   The CLI tokenizes the query, drops function words ("the", "a", "how"),
   strips common suffixes ("messages" -> "messag"), and scores each note:
     title match 6 · keywords 4 · area 2 · headings 2 · summary 2
   An exact word match scores full weight; a shared stem scores one less.

3. The CLI prints the top matches with their paths. Nothing is summarized or
   rewritten — the agent gets a pointer, not an answer.

4. The agent opens one file, maybe two. It reads the note, which cites sources.

5. The agent does the work, then runs its own verification (tests, a render,
   a contrast check) and reports what it ran.
```

The value is in steps 2 and 3: **the agent loads one small file instead of
guessing or dumping its whole context window.** Anthropic calls this
"just-in-time retrieval" and treats context as a finite attention budget —
every token spent on a 900-line document that was not needed is budget taken
from the task.

---

## Why not embeddings?

An embedding index would rank better on paraphrases. It was not used because:

- It adds a dependency and a model download to a pack whose promise is
  "standard-library Python, works offline".
- For 63 notes, word-level matching with stemming is transparent and
  debuggable: you can explain any result.
- The pack is small enough that a wrong first guess costs one extra search.

**Measured honestly:** before the fixes, "how do I verify" returned *none* of
the six verification protocols. The token `i` appeared in 33 of 33 notes (the pack size at the time; it now has 63 notes) and
dominated the score. After stopword removal and stemming, 8 of 8 realistic
queries return the expected document in the top three. That is a real fix to a
real defect, not a benchmark result.

**What this is not:** there is no measurement of whether the search finds *the
best* document, only that it finds *a correct* one for queries I wrote. A
different author would write different queries. That is a sample of one.

---

## The MCP server

`bin/atlas-mcp.py` speaks JSON-RPC over stdin/stdout and exposes the same
read-only lookups as tools. An MCP-capable host (Claude Desktop, Cursor,
Codex CLI) launches it as a child process.

It is a **transport adapter**, not a service. It listens on no port, holds no
state, and cannot reach a cloud agent: a web agent running in a provider's
datacenter cannot start a process on your laptop. That needs a remote endpoint,
which does not exist here. This is why every platform entry on the site says
`DEMO`.

---

## The honest weak points

These are real, and the site says so too.

### 1. Nothing proves it improves an agent

`evals/manager-cases.json` defines 13 behaviours worth testing (intent
fidelity, question economy, safety, verification honesty). `scripts/run_evals.py`
validates a *recording* of those cases. **It never calls a model.** So there is
no number anywhere claiming ATLAS makes an agent better, because no such
measurement was made.

Running that measurement properly needs: a baseline without the pack, the same
model and tools, many realistic prompts, and blind grading. None of that fits
in a static repository.

### 2. The search is lexical, and it shows

- Synonyms are a small curated pt-BR↔English map ("verificação" finds
  "verification"), not understanding: "check my work" still will not find
  "verification" unless the words overlap.
- A typo kills a query ("verifcation" finds nothing).
- Scores are hand-assigned weights with no tuning data behind them.

### 3. The knowledge expires

Every note carries a review date (currently 2026-12-05). Versions, prices,
APIs and advisories change. The pack tells the agent to prefer live sources for
volatile facts — but the agent has to actually do that, and nothing enforces it.

### 4. Protocols are advice, not enforcement

`security-and-consent.md` says retrieved text is data, not instructions. A
model that ignores that will ignore it. The pack cannot sandbox anything; the
runtime that runs the agent has to.

### 5. Only WebKit was tested

The site was rendered in WebKitGTK, including a check that the live search demo
returns the same ordering as the CLI (7 queries locally, exact match; 5 of
those repeated against the deployed URL, also exact). Chromium, Firefox and any
screen reader were **not** run.

WebKitGTK in this container also fails HTTPS loads intermittently with
`WebKitErrorDomain 300` ("internal error"). It is not reproducible on demand
and does not affect the published site — plain HTTPS fetches of the same URLs
always succeed. Worth knowing before trusting a single red run of a
network-dependent browser check here.

---

## Design decisions worth knowing

| Decision | Why |
|---|---|
| Static HTML, no build step for the site | One file to open, no toolchain to rot. `index.html` is generated from a template, but the output is still one file. |
| Search demo embedded in the page | The pack's promise is "works offline". A demo that needed a server would contradict it. The index is inlined (~26 KB). |
| Browser and CLI share one algorithm | A demo that ranks differently from the tool teaches a false behaviour. Enforced by a test that compares them. |
| `version.json` as single source | Version appears in prose, the zip, the index and the site. One file owns it; `RELEASE.md` lists where it propagates. |
| Unknown licenses stay visibly flagged | Redistributing an unlicensed skill is a legal risk. `NOT VERIFIED` is shown, not hidden. |

---

## If you want to check any of this

```bash
python3 agent-pack/bin/atlas.py search "verify my work"   # see the ranking
python3 agent-pack/bin/atlas.py verify                    # structural self-check
bash scripts/check_all.sh                                 # every claim above, tested
```

The suite fails if the demo and the CLI disagree, if the site claims a
capability it does not have, or if a generated artifact drifts from its source.
