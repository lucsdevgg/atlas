# Token Economy — map first (atlas-mapa-primeiro)

> Token economy and locating: map first, reading after — and only the
> reading the task asks for. Layer budgets, search before reading, excerpt
> before whole file, compact handoff, stable cache prefix. Reading less is
> not just cheaper: it is more precise.

Load this protocol when arriving cold at a pack, repository or project, when
context/cost is a concern, or before exploring anything unfamiliar. It is the
budgeted, measured companion to `context-management.md` (which decides
whether a map is worth maintaining at all) and to the budget section of
`agent-awareness.md`. For the wording of agent-to-agent messages themselves,
see `atlas-compact.md` — optional, and never a substitute for this protocol.

## Why: context is an attention budget, not a warehouse

- Every token loaded depletes a finite attention budget; the guiding rule is
  the smallest set of high-signal tokens that maximizes the chance of the
  desired outcome. Performance degrades as a gradient, not only at the
  window limit (Anthropic, context engineering, 2025-09-29).
- Measured "context rot": across 18 models, one distractor document already
  degraded performance, four degraded it more, and focused ~300-token context
  beat ~113k tokens of full context containing the same answer (Chroma,
  2025-07-14). Dumping a whole pack/repo "because it fits" costs money and
  accuracy at the same time.
- Therefore: carry light identifiers (map, paths, signatures, one-line
  summaries) and fetch heavy content just-in-time, only when the task asks.

Numbers below marked **[design]** are ATLAS project decisions anchored in the
cited sources, not measurements of this pack. Validate them by measuring the
real pack with a token counter script before quoting them as savings.

## Budgets per layer [design]

| Layer | Artifact | Budget | Anchor |
|---|---|---|---|
| L0 | Entry link / `llms.txt` map | ≤ 1,500 tokens (target 1,000) | Aider repo map default 1k |
| L1 | One index line per protocol/skill (name + trigger) | ≤ 40 tokens/item | Skill metadata ~100, here leaner |
| L2 | Body of the one activated protocol | ≤ 5,000 tokens (target 2,000–3,000) | Skill body < 5k recommended |
| L3 | Reference / example / long checklist | no cap, **0 until opened**; open one at a time | Skill resources load on access |
| — | Handoff between sessions/agents | ≤ 2,000 tokens (target 800–1,200) | Subagent distilled return 1–2k |
| — | Exploration before reporting a blocker | ≤ 6 searches + 3 excerpt reads | Anti-dead-end heuristic |

Overflow rule: if L0 passes 1,500 tokens, move items to `## Optional` or
shorten descriptions — never "accept it because it fits the window".

## The 12 rules

1. **Map first.** Arriving cold (link, new repo, new session), read only the
   map (L0). Reading the whole pack/repo "for context" is prohibited.
2. **One protocol at a time.** Choose by the index-line trigger; read only
   its body (L2). A second protocol only if the first routes to it or the
   task changes nature.
3. **Search before reading.** To find code/text: `glob` (structure) →
   `grep` (exact identifier, error message, config key) → only then read.
   Conceptual question with unknown vocabulary: try 2–3 synonyms in grep
   before concluding it does not exist.
4. **Excerpt before file.** Read the passage around the hit (function/
   section ± context). Whole file only under the conditions below.
5. **Signature before body.** To *use* a module/protocol, signature + one
   paragraph suffice. Body only to *change* or debug that module.
6. **Exploration budget.** At most 6 searches + 3 excerpt reads without
   progress → stop and report what you searched, found and still lack,
   instead of burning context in dead ends.
7. **Scripts execute, text orients.** Validation, token counting, map
   generation and repeatable checks are scripts; the agent reads only the
   output. Code that never enters context is the cheapest knowledge.
8. **Stable prefix.** Instructions and the versioned map first, with no
   timestamp on top; task/state/date last. Do not reorder the top between
   sessions — prompt cache is prefix-based, and breaking it can cost more
   than the tokens "saved" (cache reads are ~90% cheaper at major
   providers; re-check current pricing before budgeting).
9. **Handoff is an artifact, not memory.** Ending a long session/task,
   write a handoff (≤ 2,000 tokens, format below) to a file. A fact that
   lives only in the window is lost to compaction, which is lossy by design.
10. **Compaction: recall first.** When summarizing history, preserve
    decisions + why, open bugs, exact identifiers (paths, commands, numbers,
    URLs); discard raw tool output already processed. Clearing old tool
    results is the safest, lightest compaction.
11. **Map generated, never hand-maintained.** Map and index lines are born
    from each file's title/trigger via script; a map↔file divergence is a
    generator bug, fixed at the source. Date/commit go in the footer, not
    the top (rule 8).
12. **Claims require evidence.** No claim about the project from the map or
    a summary alone: verify in the file/excerpt first (checklist below).

## Project map format (L0)

One Markdown file, `llms.txt`-compatible, generated from each protocol's
title + trigger (never edited by hand — rule 11):

```markdown
# <Project> — <one-line purpose>
> Pack <version>. Cold agent: read only this map, pick 1 protocol by its
> trigger, read only it. Do not read the whole pack. References only if the
> protocol says so. Budget: map ≤1,500 tok; protocol ≤5,000 tok.

## Protocols
- token-economy (protocols/token-economy.md): locate yourself without
  reading everything. Use when arriving cold at a repo/pack.
- <name> (protocols/<name>.md): <verb + object, ≤12 words>. Use when <trigger>.

## Optional
- llms-full (llms-full.txt): whole pack concatenated. Only if total
  ingestion is explicitly requested.

<!-- generated by scripts/<generator> · commit <hash> · <date> -->
```

`llms.txt` is a proposal, not a ratified standard, and most such files get no
automatic AI traffic — its good case is exactly this one: the owner points an
agent at it. Do not promise automatic discovery. A concatenated full corpus
(`llms-full.txt`) is not part of the spec and defeats the purpose; offer it,
at most, under `## Optional`, never as the default entry.

For code, the equivalent map is a ranked signature map (files + important
classes/functions with types, no bodies), as in Aider's repo map: tree-sitter
extracts definitions/references, a graph ranking selects what fits the token
budget (default 1k). The agent then knows which files to ask for. For docs/
protocols, the "symbol" is: title + one-line purpose + trigger + anchors.

## Layered summaries (per file/protocol)

- **1 line (≤ 40 tokens):** name + purpose + trigger. For locating. Never
  execute from it — a one-line summary drops exceptions and exact numbers.
- **1 paragraph (≤ 120 tokens):** top of the protocol body — when to use,
  input, output, main prohibition. Reading only it tells you whether you
  opened the right file.
- **Body (≤ 5,000 tokens):** numbered rules, few diverse canonical examples
  (not edge-case lists), checklist.
- **Reference (L3):** detail, history, long examples. Linked from the body
  with its opening condition ("open if X").

The trigger description decides activation: verb + object + "use when…" (and
"do not use when…" if a confusable neighbor exists). A vague trigger means
the right protocol never opens — economy that becomes absence. Metadata is
not free at scale either (dozens of always-loaded descriptions cost
thousands of tokens per session), so keep index lines short and the pack
lean; one map can replace dozens of loose descriptions for a cold agent.

## Excerpt vs whole file

**Read an excerpt (default)** when: you already know the symbol/section; you
will use, not change, the module; the file is over ~300 lines [design]; you
only need to confirm one fact.

**Read the whole file** when: you will edit it (needs full local context);
it is ≤ ~300 lines and is the task target; the excerpt contradicts the map/
summary (staleness signal — read whole and fix the map); it is an activated
L2 protocol body (designed to fit the budget); it is the project's
instruction file (`AGENTS.md`/`CLAUDE.md`, designed short — guidance aims
under 200 lines, because bloated instruction files reduce adherence).

**Never read whole:** lockfiles, bundles/minified output, `llms-full.txt`,
long history/changelog, raw log output — grep inside them.

Search strategy, honestly: no retrieval method wins everywhere. Grep is
exact, always fresh and free to index; semantic/embedding search helps
conceptual questions with unknown vocabulary, at the price of an index that
can go stale against the working tree. For projects of the owner's size
(personal repos, dozens of files to a few thousand lines), grep + map are
enough; an embedding index is infrastructure without return. Vendor numbers
for semantic gains are internal benchmarks — treat with discount.

## Compact handoff (≤ 2,000 tokens)

```markdown
# Handoff — <task> · <date>
## Goal
<1–2 lines, owner's wording>
## Decided (do not reopen without new reason)
- <decision> — because <short reason>
## State
- Done: <files/commits/tests, exact paths, evidence>
- Open: <bug/blocker, exact error>
## Next step
<1 concrete action + exact command, if any>
## Do not
- <prohibition/trap discovered>
## Pointers
- <path/URL> — <what is there, 1 line>
```

Fill-in template: `templates/handoff.md`. A good handoff is a structured
artifact (goal, decisions + why, state, next steps, exact identifiers), not
free-prose summary of a transcript. Subagents follow the same shape: explore
in a clean window, return a distilled 1,000–2,000-token summary.

The end-of-project Atlas use report follows the same economy: it reuses
notes already produced, targets ~300–600 output tokens, and is presented
at the start of non-trivial work in one line, together with this protocol
— see `contribute-use-report.md`. Cheap is the claim, never free.

## Claim → evidence checklist

Before claiming anything about the pack/project to the owner or another agent:

- [ ] The claim came from reading the file/excerpt, not only the map,
      summary or handoff? If from the map, open the source.
- [ ] Path + line/section cited and checked against the current version
      (map commit/date match the repo)?
- [ ] Every number (tokens, price, %, limit) has a source, or is marked as
      estimate/design?
- [ ] Every command cited was run, or copied verbatim from the instruction
      file?
- [ ] If the source is a third-party index/summary (semantic search,
      compaction), was it confirmed by grep/reading?
- [ ] What was **not** verified is declared as not verified, not omitted?

## Risks and when not to apply

- **Stale map** points at a renamed file/removed protocol → wasted turns or,
  worse, confident obedience to an old rule. Mitigation: generated map,
  footer date/commit, cheap verification before claiming (rule 12).
- **Summary loses the critical detail**: exception, exact number, stop
  condition vanish in one line. Mitigation: one line locates, never
  executes; un-summarizable fields (commands, limits, prohibitions) stay
  verbatim in map/handoff.
- **Distractors**: related-but-irrelevant material degrades more than random
  material. The map lists only what exists and matters; "maybe useful" goes
  to `## Optional`.
- **Tiny/one-off task:** no map, no ceremony. Proportionality wins — a
  one-file edit does not need L0–L3 (see `context-management.md`).

## Credits and sources (reviewed 2026-12-12)

Original ATLAS synthesis (CC BY 4.0) of the sources below; registry entries
S30–S36 in `sources/registry.md`. Secondary/vendor numbers are marked as
such in the research record and must be re-checked before budgeting.

- Anthropic — Effective context engineering for AI agents (2025-09-29):
  attention budget, just-in-time identifiers, compaction, subagent returns.
  https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Chroma — Context Rot (2025-07-14): degradation with input length,
  distractors, focused vs full context.
  https://upsolve.ai/blog/context-rot
- Aider — Building a better repository map with tree sitter (2023-10-22):
  ranked signature map, 1k-token default budget.
  https://aider.chat/2023/10/22/repomap.html
- Anthropic — Agent Skills overview: progressive disclosure layers and
  their costs (~100-token metadata, <5k body, resources on access).
  https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Jeremy Howard — The /llms.txt file (2024-09-03, rev. 2026-08-10): H1 +
  blockquote summary + linked index + `## Optional`.
  https://llmsx.org/reference/spec/
- Prompt caching mechanics and agent-workload savings (secondary
  compilations of provider pricing; verify current prices):
  http://bartlomiejkrupa.dev/articles/llm-cost-optimization/
- Grep vs semantic retrieval comparisons (secondary): no method wins
  everywhere; grep exact/fresh, embeddings help unknown vocabulary.
  https://cms.llms.blog/how-your-coding-agent-reads-your-codebase-four-strategies-compared/
