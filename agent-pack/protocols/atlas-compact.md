# Atlas Compact — optional compact notation (not a magic language)

> Atlas's optional compact language: telegraphic English register for
> agent-to-agent communication, fixed handoff fields and compressed
> tabular data. Honest: there is no magic agent language — invented
> symbols do not help and break weak models. With the owner, always normal
> Portuguese.

Load this protocol only when agent-to-agent wording itself is the cost
(handoffs, logs, status, repeated instructions, large uniform data) and the
model/host is known. It is a register, not a new language, and it is
optional per task/model with a readable fallback. Token *loading* economy
(map, budgets, search-first) lives in `token-economy.md`; this file is about
token *wording* economy.

## The honest verdict first

There is no universal invented/symbolic language that makes any model think
better just by being symbolic. What the evidence supports:

1. **Telegraphic English + lean Markdown** for internal instructions costs
   fewer tokens than prolix Portuguese or JSON/XML, with no relevant
   measured quality loss. Portuguese pays a token premium vs English
   (~1.48× in GPT-4-era tokenizers, roughly half that premium in newer
   ones, sample-dependent) — an economy argument, not a reasoning
   argument, and never a reason to remove Portuguese from the owner's
   interface. Content whose object *is* Portuguese stays Portuguese.
2. **Uniform tabular data compresses well**: CSV / Markdown-table (TOON
   after testing on the target model) run ~30–60% below indented JSON for
   reading. JSON + schema remains the format for machine consumption.
3. **Telegraphic output** saves real but modest amounts in coding agents
   (~8.5% of output in one JetBrains test, not the marketed ~65% — most
   agent tokens are files, thinking, tools and code). Short-draft visible
   reasoning (≤5 words/step) can match verbose reasoning on mechanical
   tasks at a fraction of the tokens, with a small accuracy cost.
4. **Invented symbols do not help.** A common symbol costs about one token,
   same as the short word it replaces; exotic glyphs cost several tokens.
   Worse, weak models parse symbol instructions and silently disobey them
   (one preprint: 100% parse, 26% operator fidelity on a small model).
   Chinese/emoji/glyph shortcuts are tokenizer-dependent myths, not
   universal compression.
5. **Compressing input can raise total cost**: models compensate with
   longer output while accuracy drops. Measure realized total cost
   (input + thinking + output + retries), never the prompt alone.
6. The true efficient agent language in research is latent (embeddings /
   shared KV-cache) — inaccessible through common APIs, unauditable, and
   out of scope here. Today's ceiling is well-designed text + tool/ID
   references + prompt cache.

## Three channels — do not confuse them

| Channel | Controlled by | Compact helps? |
|---|---|---|
| Internal thinking/reasoning | Host parameter (`effort`/budget), when exposed | No — prompt tricks do not guarantee changing it |
| Visible text the agent writes (reply, handoff, log) | Instruction: format, length, register | Yes — this is where telegraphic output pays |
| Text the agent reads (system, skill, tool result) | Pack design: format, cache, ID reference | Yes, carefully — instruction words can be payload |

Expose thinking effort per task (low for mechanical, high for design/risk);
never promise thinking savings via prompt wording. And keep the stable
prefix stable: a cached prefix can be worth more than compression —
compress what varies, stabilize what does not.

## The register (Atlas Compact, AC)

- **Base:** telegraphic English + minimal Markdown. Short sentences, verb
  first, drop articles/copula only when meaning is unchanged.
- **Never compress:** negation, scope ("only", "except", "never"), numbers,
  names, paths, commands, acceptance criteria. These are the first victims
  of compression and the most expensive to get wrong.
- **Delimit clearly:** headings, fences or tags with descriptive names so
  instruction never mixes with data. Delimitation is not compression;
  XML/JSON "because structured" adds cost without measured gain for
  instructions.
- **Pseudocode only for logic/state** (`if X: do Y else: stop`). Turning
  nuanced prose into invented pseudo-code adds syntax without executable
  semantics — false precision.
- **Reference by ID/path/tool** instead of inlining content the reader can
  fetch (see `token-economy.md`).

### Fixed handoff fields

Readable by human and model, parseable by both:

```text
TASK: <one line>
IN: <ids/paths>
OUT: <file/format>
DO: 1. ... 2. ...
NOT: <prohibitions, scope limits>
DONE-WHEN: <acceptance criteria, verbatim>
EVID: <commands run + results, or "not verified">
RISKS: <open risks/blockers>
NEXT: <one concrete action>
```

### Dictionary (≤ 20 stable abbreviations, defined once)

Defined once in the cacheable prefix; only obvious or already-used
abbreviations. No private glyphs; universal operators (`→`, `≠`, `≤`) only
when they replace a whole phrase, and only after testing on the host.

| Abbr | Means | Abbr | Means |
|---|---|---|---|
| AC | Atlas Compact | AC-Lite | weak-model profile (below) |
| L0–L3 | loading layers (`token-economy.md`) | tok | tokens |
| ctx | context | TASK | goal, one line |
| IN | inputs (ids/paths) | OUT | deliverable file/format |
| DO | ordered actions | NOT | prohibitions/scope |
| DONE-WHEN | acceptance criteria | EVID | evidence produced |
| RISKS | open risks/blockers | NEXT | next concrete action |
| PTR | pointer (path/URL + 1 line) | WIP | in progress, not done |

That is the whole dictionary. A private dictionary must be sent, read and
remembered; if savings-per-use × uses < legend cost + errors, it loses —
the full "caveman" skill adding ~1,000–1,500 input tokens/turn is the
cautionary example. Adding an abbreviation requires the A/B test below.

### Tabular and structured data

| Use | Default | Avoid |
|---|---|---|
| Instruction/rule for an agent | Lean Markdown / telegraphic English, short lists | XML/JSON just to "look structured" |
| Delimiting untrusted document/input | Named tags or fences | Loose heading with no closing |
| Large uniform table/list (read-only) | CSV / Markdown-table; TOON only after target-model test | Indented JSON repeating keys per row |
| Nested data for a model to read | YAML or Markdown key-value | Verbose XML |
| Output a program consumes | JSON + schema / structured output, uncompressed | "Almost JSON" Markdown |
| Agent→agent handoff | Fixed fields above | Private symbols without legend |

Compress data the model only reads; never compress a format it must
*generate with exact parse* (tool calls, schemas) without cheap validation
— parse failures cascade across turns and retries erase the saving.
Algorithmic compression of redundant context (e.g. LLMLingua, up to ~20×
with small loss on redundant examples/documents) is a different thing from
hand-abbreviating instructions, where every word may be payload.

## AC-Lite: weak-model profile

Weak/unknown models fail first under compression — what a strong model
"understands", a weak one parses and disobeys. AC-Lite is therefore:

- Fixed handoff fields + complete short sentences in simple English.
- No new abbreviations, no symbols, no aggressive short-draft reasoning.
- 1–2 worked examples in the exact format.
- Automatic fallback: if parse/obedience fails in test, return to normal
  Markdown for that model — do not debug the notation on a live task.

## When to use / when never to use

**Use AC:** agent→agent handoff, log/status, task lists, large tabular
data, repeated instructions, known strong model, output that becomes
another agent's input (compact pays twice there).

**Never use AC:**

- With the owner — final answers to Lucas are always normal Portuguese,
  with nuance, tone and uncertainty intact. Legibility for the human is a
  safety feature, not overhead.
- Decisions with nuance/risk, new or complex instructions, safety/scope
  rules (clear redundant prose is cheap next to the error).
- Weak/unknown model without a passed test (use AC-Lite or plain Markdown).
- Final human-facing text, or anything where ambiguity is expensive.

## Adoption criterion: A/B on total cost (mandatory)

AC is adopted per host/model only after measurement, never by vibes:

1. Pick 10–20 real ATLAS tasks; run each in lean Markdown and in AC.
2. Measure **realized total cost** (input + thinking + output + retries),
   task success, and wall time — not message tokens.
3. Adopt only if ≥ 15% total saving with no success drop. Otherwise keep
   lean Markdown, which already captures most of the gain without risk.
4. Record host, model, date, tasks and numbers where the decision lives
   (changelog/compatibility), so the next agent inherits evidence, not lore.

Until that test exists for a host, AC there is `DEMO` — designed, not
measured — and the default stays lean Markdown + normal Portuguese to the
owner.

## Credits and sources (reviewed 2026-12-12)

Original ATLAS synthesis (CC BY 4.0); registry entries S37–S44 in
`sources/registry.md`. Preprints and vendor/blog benchmarks are marked as
such in the research record; numbers are sample- and tokenizer-dependent.

- Petrov et al. (NeurIPS 2023): token premium per language; Portuguese
  ~1.48× vs English (cl100k). https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2305/2305.15425v2.pdf
- Format comparisons (instructions vs data): XML adds tokens without
  measured gain; Markdown/YAML/CSV win by use case.
  https://www.improvingagents.com/blog/best-nested-data-format
- LLMLingua (Microsoft, EMNLP 2023): algorithmic compression of redundant
  context, up to ~20× with small loss. https://arxiv.org/html/2310.05736v2
- JetBrains Caveman test via InfoWorld: ~8.5% output saving in real
  engineering tasks, no detected quality change.
  https://www.infoworld.com/article/4193775/talk-like-a-caveman-prompts-save-tokens-but-far-less-than-promised.html
- CAVEWOMAN (preprint): compressing output saves; compressing input raises
  realized cost. https://arxiv.org/pdf/2606.24083
- Chain of Draft: ≤5 words/step, fraction of CoT tokens, small accuracy
  cost. https://arxiv.org/html/2502.18600v2
- MetaGlyph (preprint): symbol instructions cut tokens but operator
  fidelity collapses on weak models. https://arxiv.org/pdf/2601.07354
- TOON format + independent agentic evaluation: tabular compression works
  for reading; tool-call compression does not pay after retries.
  https://github.com/toon-format/toon · https://arxiv.org/html/2605.29676
