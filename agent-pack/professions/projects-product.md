---
title: "Projects & Product — planning, specification, prioritization and delivery"
category: projects-product
version: 0.6.0
updated: 2026-12-12
keywords:
  - project management
  - product management
  - specification
  - spec-driven development
  - roadmap
  - prioritization
  - acceptance criteria
  - delivery
  - gestão de projeto
  - gestão de produto
  - especificação
  - planejamento
  - priorização
  - critérios de aceite
  - entrega
  - produto digital
---

# Projects & Product

> **Resumo pt-BR:** Como transformar uma ideia vaga em trabalho entregável sem
> burocracia desnecessária: definir problema e público, escrever uma spec
> proporcional ao risco, priorizar com evidência, fatiar em entregas verificáveis
> e fechar com prova — não com impressão. Cerimônia escala com risco e
> irreversibilidade, nunca com hábito. Se a tarefa é trivial e reversível,
> faça direto e não carregue este arquivo inteiro.

## When to load

- Planning a feature, product, site, app, or multi-step project before building.
- Writing or reviewing a spec, PRD, pitch, roadmap, or task breakdown.
- Prioritizing competing ideas, requests, or backlog items.
- A project is stuck, growing without bound, or "almost done" for too long.
- Deciding scope: what is in, what is out, what can be cut to ship.
- Handoff between people or agents where state must survive the session.
- Portuguese triggers: planejar projeto, escrever spec, priorizar, roadmap,
  escopo, entrega, produto, MVP, critérios de aceite.

## When NOT to load

- A trivial, reversible, self-contained task (rename, typo, one-line fix,
  direct factual answer). Do it, verify it, report it. No spec ceremony.
- Pure implementation of an already-approved, unambiguous plan — load the
  engineering guidance for that stack instead.
- Pure visual design, copywriting, or marketing execution with scope already
  fixed — see `business-marketing.md` or the web-studio modules.
- Legal, financial, medical, or contractual decisions. This file can structure
  the decision; it cannot make it. Escalate to the human / a professional.
- Estimating a date to please someone. If confidence is low, say so and give
  order + dependencies instead of inventing a deadline.

## Principles

1. **Problem before solution.** Name who has the problem, in what situation,
   what they do today, and what "better" looks like. A solution in search of
   a problem is inventory, not product.
2. **Proportionality.** Ceremony scales with risk, irreversibility, cost, and
   number of people affected — not with habit or with how impressive the
   document looks. Small task, small artifact; risky bet, written pitch.
3. **What/why before how.** Separate the behavior contract (what the user
   gets, why it matters) from the technical approach (how it is built).
   Mixing them early locks in a stack before the problem is understood.
4. **Fixed time, variable scope — when time is the constraint.** Decide the
   appetite ("how much time is this worth?") before designing, then hammer
   scope to fit. The opposite (fixed scope, slipping time) is how projects
   never end. When scope is truly fixed (compliance, contract), say so and
   price the time honestly instead.
5. **Evidence before claims.** "Done", "users love it", "faster" need an
   artifact produced in this session: test output, rendered page, measured
   number, dated source. Impressions are labeled as impressions.
6. **One primary outcome per slice.** Each delivery should move one
   observable thing. If a slice needs three outcomes to justify itself,
   split it or question it.
7. **Write decisions down where the next reader will find them.** Memory is
   not state. Spec, decision log, and handoff live in the repo/project, dated.
8. **Saying no is product work.** Explicit no-gos and a "not now" list protect
   the yes. Unbounded scope is a decision too — usually a bad one.
9. **Users' words over internal jargon.** Specs and roadmaps use the language
   of the person with the problem. Internal codenames get translated at the
   boundary.
10. **Reversibility first.** Prefer the smallest step that produces real
    feedback and can be undone. Irreversible steps get approval, backup,
    and a rollback note before execution.

## Standards & patterns

### Choosing the artifact size

| Situation | Artifact | Typical size |
|---|---|---|
| Trivial, reversible, one person | Task line + acceptance check | 1–3 lines |
| Small feature, known codebase | Brief: goal, scope, no-gos, checks | Half a page |
| New feature / change to existing behavior | Spec or change proposal (below) | 1–3 pages |
| New product / large bet | Pitch or PR/FAQ + spec + roadmap entry | Pitch ≤1 page + FAQ |
| Recurring navigation in a big repo | Project map, dated, re-verified | 1 page, maintained |

If the artifact costs more than the work it describes, shrink the artifact.

### Spec format (behavior contract)

Adapted synthesis of spec-driven practice (see Sources). Keep technology
choices out of the spec; they belong in the plan/design.

```text
# <Feature / change name>
Status: draft | approved | in progress | done | archived   Date: YYYY-MM-DD
Owner: <who decides>                                       Appetite: <time box>

## Problem
Who, in what situation, doing what today, with what pain/cost.
Evidence: <quote, ticket, metric, observation — with date/source>

## Goal / outcome
What will be observably different, for whom. One primary outcome.

## Scope
In:  ...
Out (no-gos): ...        <- explicit, not implied

## Requirements
### Requirement: <name>
The system SHALL <observable behavior>.
#### Scenario: <name>
- WHEN <trigger / condition>
- THEN <observable result>
- AND <edge case result, if relevant>

## Acceptance criteria
- [ ] <check a third party could run and pass/fail>
- [ ] <check for the main edge case / failure mode>

## Risks & rabbit holes
Known unknowns, dependencies, things that could blow the appetite.

## Open questions
Only questions whose answer changes scope, risk, or cost. With defaults.
```

Rules that make specs work:

- Requirements state **behavior**, not implementation ("SHALL let the user
  switch theme", not "add a `ThemeToggle` component using localStorage").
- Every requirement has at least one concrete scenario; happy path plus the
  most likely failure/edge case. Vague adjectives ("fast", "modern",
  "intuitive") are replaced by a checkable condition or deleted.
- Deltas for existing systems are marked **ADDED / MODIFIED / REMOVED** so a
  reviewer sees the change, not a rewritten world.
- Clarify ambiguity before planning: a short list of material questions
  (a handful at most), answers folded back into the spec. Do not interrogate
  the human about details they delegated and that change nothing.
- The spec is reviewed and approved **before** code when cost/risk justify
  it. Approval is explicit; silence is not consent for consequential work.

### Pitch format (for bets worth arguing about)

Five ingredients, one page: **Problem** (with a real use case), **Appetite**
(time worth spending, set before designing), **Solution** (rough sketch at
the right abstraction — breadboard/fat-marker level, not pixel-perfect),
**Rabbit holes** (known complications to avoid), **No-gos** (explicitly
excluded). Shaped work is rough but not vague: bounded, solved at the core,
free in the details. If the pitch cannot fit the appetite, narrow the
problem or break off a meaningful part — do not quietly extend the box.

### PR/FAQ (working backwards, for new products)

Write the launch announcement before building: headline naming the product,
subheading naming the customer and benefit, problem paragraph in the
customer's words, solution paragraph stating how it beats what they use
today, and how to start — under one page, plain language, no internal
metrics. Then an FAQ in two halves: external (price, switching effort, what
it does not do) and internal (cost, feasibility, dependencies, legal/
operational risk, top reasons it could fail). If the press release is not
exciting or the FAQ cannot be answered honestly, the idea dies on paper —
which is the point. Most PR/FAQs should not become products.

### Plan and task breakdown

- Plan = technical approach: stack/architecture choices, data model,
  contracts/interfaces, migration and rollback, test strategy. It answers
  "how", and it is reviewed against the spec and the project's standing
  principles (constitution: quality, testing, maintainability rules that
  apply to every feature).
- Tasks = small, ordered, checkable units. Each task names: exact files/
  areas touched, the behavior it delivers, and the verification step
  (command to run, page to render, scenario to check) with the expected
  result. A task without a verification step is a wish.
- Order by dependency and by risk: prove the riskiest unknown first
  (spike/prototype), then build vertical slices (one thin end-to-end path
  that works) before widening. Horizontal layers that only meet at the end
  hide integration risk until it is expensive.
- Group tasks into scopes: meaningful chunks that can be finished and shown
  independently. Progress is reported per scope ("login scope done, billing
  scope uphill — unknowns remain"), not as a percentage invented from task
  counts.

### Prioritization

- **RICE** for comparing candidates on one list:
  `score = (Reach × Impact × Confidence) / Effort`.
  Reach = people/events affected in a fixed period (real count, same period
  for all). Impact per person on a fixed scale (3 massive, 2 high, 1 medium,
  0.5 low, 0.25 minimal). Confidence 100% / 80% / 50% (below that it is a
  moonshot, decide on other grounds). Effort in person-time, all disciplines
  included. The score is "impact per time worked" — useful for ranking
  inside one list, meaningless across teams or as an absolute threshold.
  Show the inputs; a score with hidden inputs is false precision.
- **Appetite / betting** for committing capacity: shaped pitches compete for
  a fixed cycle; what is not bet on is not scheduled, and there is no
  ever-growing backlog pretending to be a plan. Unfinished at the end of the
  box does not auto-extend — re-pitch with new information or drop it
  (circuit breaker).
- **MoSCoW-style scope hammering** inside a delivery: must-haves (core
  value), nice-to-haves (cut first, marked explicitly), no-gos. Cutting
  scope to ship the core is professional judgment, not lowered quality.
- Whatever the method: state the goal each item serves, the evidence for
  reach/impact, and what was decided against. Prioritization without a
  "not now" list is just a wish list sorted by enthusiasm.

### Roadmap

- Default format: **Now / Next / Later** by confidence, not by date.
  Now = actively being built, scoped, owned, measured. Next = validated
  problems queued next, scope still forming. Later = direction/themes,
  low detail on purpose. Detail decreases to the right because knowledge
  does; a Later column as detailed as Now is fabricated certainty.
- Cards are problems/outcomes with a measure, not feature promises.
  "Repeat customers retype the same order → share of repeat orders via
  reorder" beats "Reorder button — Q3".
- Include: owner, last-reviewed date, 2–3 goals with one measure each, and
  a **Not now** list. Add a dated disclaimer: current plan, not a commitment
  to features/dates, review cadence stated.
- Dates only where real: external deadline, contractual date, or high-
  confidence in-progress work (give a range). Never invent a date to end a
  conversation — it will be repeated to a customer by afternoon.

### Metrics that matter vs vanity metrics

Define metrics with Goals → Signals → Metrics: state the goal first, choose
an observable signal, then quantify it. A metric with no goal is decoration.

| Matters (decision-changing) | Vanity (looks good, decides nothing) |
|---|---|
| Task success: completion rate, time, error rate on the core task | Page views / impressions alone |
| Activation: % of new users reaching first value, time to it | Total registered accounts (cumulative) |
| Retention: cohort still active after N periods; churn | Follower/subscriber count alone |
| Adoption of the specific feature by its target segment | Downloads without active use |
| Happiness: satisfaction / perceived ease, sampled steadily | Cherry-picked testimonials, star average with no n |
| Revenue per customer, conversion rate with denominator + period | "Engagement" with no definition |
| Support tickets per active user on the changed flow | Lines of code, commits, tasks closed |

HEART is a useful menu (Happiness, Engagement, Adoption, Retention, Task
success) — pick the categories that fit the product, explicitly skip the
rest, and never report a metric without denominator, period, and segment.
Engagement without task success can mean people are stuck, not delighted.

### Delivery and closing the loop

- Ship in slices that can be shown and verified; each slice updates the
  spec/tasks state (done means checked, not written).
- Converge check before declaring done: re-read spec + acceptance criteria
  against the actual result; list gaps as new tasks or explicit scope cuts.
- Archive the change: merge delta specs into the standing spec/source of
  truth, record decisions and dates, keep the audit trail. Stale specs that
  contradict the product are worse than no spec.
- Report: what changed, what was verified and how, what was not checked,
  remaining risks, one sensible next action. No invented percentages.

## Anti-patterns

- **Heavy ceremony for a trivial task.** Constitution + spec + plan + tasks
  to rename a button. Proportionality is a law, not a suggestion.
- **Spec as implementation dump.** Class names and library choices in the
  behavior contract; or the opposite, a spec so vague ("improve UX") that
  any result passes.
- **Estimate theater.** Precise dates/points for unshaped work; confidence
  hidden; deadline invented to end the meeting.
- **Fixed scope, slipping time, no circuit breaker.** The project that is
  always two weeks from done.
- **Backlog as strategy.** Hundreds of unranked requests treated as a plan;
  nothing ever deleted; "not now" never said.
- **Vanity-metric roadmap.** Prioritizing by views/followers/downloads while
  task success and retention quietly rot.
- **Promise without evidence.** Launch claims, testimonials, counters, or
  urgency that cannot be sourced. Mark unknowns; do not invent proof.
- **Building the whole horizontal stack first.** Backend complete, frontend
  complete, integration surprise at the end.
- **Scope creep by silence.** Additions absorbed without re-checking appetite
  or approval; no-gos quietly violated.
- **Questionnaire intake.** Ten questions for a low-risk request; asking what
  the workspace/code already answers; one question at a time when they could
  be bundled — or the reverse, guessing on a consequential ambiguity.
- **Handoff by memory.** State kept in chat/head instead of a dated file the
  next agent or person can read.

## Workflow

1. **Parse.** Outcome, deliverable, audience, constraints, exclusions,
   success evidence. Restate in 1–2 lines. Preserve the human's intent;
   "help me explore" is not permission to implement.
2. **Triage size.** Trivial/reversible → act directly. Otherwise choose the
   artifact size from the table above and say which one and why.
3. **Inspect before asking.** Read the project: README, AGENTS.md/local
   guidance, existing specs/roadmap, relevant code paths (map → trace →
   depth, only as far as needed). Never ask what the workspace answers.
4. **Clarify blockers only.** Bundle the few questions that materially change
   scope, risk, cost, or direction; offer a recommended default for each.
   State reversible assumptions and proceed on the rest.
5. **Shape.** Problem + evidence, appetite, rough solution, rabbit holes,
   no-gos. For a new product, draft the PR/FAQ first and run the "so what —
   meaningfully better than today's alternative?" test.
6. **Specify.** Behavior contract with requirements, scenarios, acceptance
   criteria. Mark deltas ADDED/MODIFIED/REMOVED for existing systems.
7. **Prioritize / bet.** Rank candidates (RICE inputs shown, or appetite
   betting); write the Not-now list; place outcomes on Now/Next/Later.
8. **Plan.** Technical approach, contracts, data, risks, test strategy,
   rollback. Check against project principles/constitution if one exists.
9. **Break into tasks/scopes.** Small, ordered, each with files/areas and a
   verification step. Riskiest unknown first; vertical slices.
10. **Get explicit approval** at consequential boundaries (scope commitment,
    spend, publish, delete, external send). Silence is not consent.
11. **Execute in slices**, updating task/spec state as checks pass. Hammer
    scope (nice-to-haves first) when the box tightens; escalate instead of
    silently extending.
12. **Converge and verify.** Spec vs result, acceptance criteria run,
    metrics defined with denominator/period. Report verified / inferred /
    unchecked separately.
13. **Archive and hand off.** Merge deltas into the standing spec, date the
    roadmap review, write state down for the next reader.

## Verification checklist

| Claim | Evidence required |
|---|---|
| "Problem is real" | Dated quote/ticket/metric/observation, source named |
| "Scope is agreed" | Spec/pitch with in/out/no-gos + explicit approval |
| "This is the priority" | Ranking inputs shown (reach/impact/confidence/effort or appetite), Not-now list exists |
| "Roadmap is current" | Owner + last-reviewed date + disclaimer; Now items have owners |
| "Task is done" | Its verification step run in this session, output read |
| "Feature meets spec" | Acceptance criteria checked one by one against the result |
| "Users benefit" | Task-success/activation/retention metric, denominator + period + segment |
| "It is faster/better" | Before/after measurement, same conditions, method stated |
| "Ready to ship" | Converge check done; gaps listed as tasks or explicit cuts; rollback noted if irreversible |
| "Handoff is complete" | Dated state file in the project, not only chat memory |

## Sources & credits

Original synthesis in ATLAS's own words; no third-party text reproduced.
Checked 2026-12-12. License `unknown` = no explicit license verified for
reuse; link and summarize only.

| Source | URL | License | What was adapted |
|---|---|---|---|
| GitHub Spec Kit | https://github.com/github/spec-kit | MIT | Constitution → specify (what/why) → plan → tasks → implement → converge flow; spec before code, reviewed artifacts |
| OpenSpec (Fission-AI) | https://github.com/Fission-AI/OpenSpec/ | MIT | Change folder (proposal/specs/design/tasks), delta specs ADDED/MODIFIED/REMOVED, SHALL + WHEN/THEN scenarios, archive step; v2.4.2 (2026-12-21) compressed the Explore skill ~3,300 -> ~1,400 words with progressive-disclosure references — run `openspec update` after upgrading |
| Superpowers (obra / Jesse Vincent, Prime Radiant) | https://github.com/obra/superpowers | MIT | Brainstorming before building (alternatives, design approval gate), writing-plans (small tasks, exact files, verification steps) |
| Shape Up — Ryan Singer, Basecamp | https://basecamp.com/shapeup | unknown (free to read; copyright Basecamp) | Pitch ingredients, appetite, fixed time/variable scope, scope hammering, circuit breaker, scopes |
| Working Backwards PR/FAQ — Amazon practice, Bryar & Carr | https://www.pmmkb.com/framework/working-backwards-pr-faq | unknown | Press-release-first, external/internal FAQ split, so-what test (secondary summary) |
| RICE — Sean McBride, Intercom (2018) | https://resources.rework.com/libraries/project-management/rice-prioritization | unknown | Formula and fixed Impact/Confidence scales (secondary summary) |
| HEART — Rodden, Hutchinson & Fu, Google (CHI 2010) | https://resources.rework.com/libraries/growth-frameworks/heart-framework | unknown | Five metric categories + Goals-Signals-Metrics process (secondary summary) |
| Now/Next/Later roadmap — ProdPad/Janna Bastow tradition | https://whimsical.com/learn/guides/product-roadmap | unknown | Confidence horizons, outcome cards, Not-now list, dated disclaimer (secondary summary) |
| ATLAS task-lifecycle protocol | protocols/task-lifecycle.md | CC BY 4.0 (ATLAS original) | Intake proportionality, blocker questions, brief structure, closing report |
| ATLAS context-management protocol | protocols/context-management.md | CC BY 4.0 (ATLAS original) | Progressive inspection, project map only when reuse justifies cost |
| ATLAS web-studio 01 product & content | knowledge/web-studio/01-product-and-content.md | CC BY 4.0 (ATLAS original) | Brief → contract, one primary action, evidence over invented proof |
| ATLAS catalog (skills.json) | catalog/skills.json | CC BY 4.0 (ATLAS original) | Checked 2026-12-12: no `projects` skill entry exists in the catalog yet — honest gap, nothing adapted from it |

Limits: secondary summaries were used where the primary book/paper is
paywalled or not freely licensed; verify against the primary source before
quoting. Frameworks are heuristics from specific companies/contexts, not
laws; adapt appetite, cycle length, and scales to the team in front of you.

## House i18n pattern — Lucas (2026-12-17)

Scaffold decision for Lucas's user-facing products, unless he says otherwise:
English original/default, language selector on first open, choice persisted
in `localStorage`, applied consistently across pages/sessions, selector stays
reachable, `<html lang>` follows the choice, one string dictionary per
language. This overrides generic "PT-BR UI by default" and "resist i18n
scaffolding" advice for his products — the second language is a known
requirement, not speculation. Acceptance rows: first-open selector, reload
persistence, full-surface switch, no wrong-language flash. (Design detail:
professions/design-ux.md, same heading.)
