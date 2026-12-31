# ATLAS Changelog

Pack contract versions. Version source of truth: `agent-pack/version.json`.
Each entry says what changed and what an agent/human should do differently.
Deprecated rules are announced here one version before removal.

## Unreleased

### Fixed
- **Stale compatibility surfaces**: homepage, `BOOTSTRAP.md`, both `llms.txt` and `README.md` now state the dated matrix (Muse TESTED 2026-12-29; custom harness and web agent PARTIAL; other hosts DEMO), BOOTSTRAP lists tag `v0.11.0` and per-host seals, sitemap lists `/privacy.html`, and llms Optional items are all links — guarded in `check_site.py`/`check_consistency.py`.
- **Production `/agent-pack.zip` 404**: the zip is gitignored, so git deploys served no zip while checks stayed green (missing local zip was a vacuous pass). `vercel.json` buildCommand now zips `agent-pack/` at deploy time, `verify_zip_fidelity.py` simulates that exact command in a temp dir, and `scripts/smoke_production_zip.py` proves the live zip after deploy (no skip mode).

### Added
- **Live-clock reference, easy to find**: site section https://atlas-lg.vercel.app/#clock (nav “Clock”, live display), pack files `agent-pack/clock.json` (single source), `AGENTS.md` step 2, `BOOTSTRAP.md`, both `llms.txt`, and offline command `atlas now` (`--tz <IANA zone>`, `--json`; machine clock labeled honestly, never an invented IANA zone). `check_consistency.py` fails if site, files or commands drift from `clock.json`, so every update moves them together. Do differently: find the date/time at #clock / `atlas now` / `/api/now` instead of guessing.
- **Atlas start sheet** (`agent-pack/protocols/contribute-use-report.md`, wired into `AGENTS.md`/`BOOTSTRAP.md`): on first Atlas start the agent bundles 4 optional questions (install mode, language, anonymous report draft, attach answers) into its summary, answered with only a letter sequence (e.g. `ABSS`). "skip"/silence/task-only = defaults and it is never re-asked; no deadline/expiry/pressure, no answers pre-filled from accounts/files/location/memory, and drafting vs attaching answers need separate explicit consent before anything is sent. Do differently: ask once, lightly, then proceed either way.

## 0.11.0 — 2026-12-28

### Added
- **Web-3D skill** (`agent-pack/.agents/skills/web-3d/SKILL.md`, mirror in `agent-pack/skills/`): three.js/R3F scenes, procedural and glTF models (inspect, fix, optimize without losing part names), shaders/particles, mobile performance budgets and visual proof. Original ATLAS synthesis (CC BY 4.0) adapting credited MIT methods (CloudAI-X, emiliodominguez, iart-ai, cesartevisual; pins in the skill). Catalog 63 -> 65 entries with blender-3d; notes 64 -> 66.
- **Blender-3D skill** (`agent-pack/.agents/skills/blender-3d/SKILL.md`, mirror in `agent-pack/skills/`): procedural modeling by script (headless bpy first), Geometry Nodes, retopology/UV/PBR, export-reimport-verify gate. Original ATLAS synthesis (CC BY 4.0) adapting credited MIT/Apache-2.0 methods (EL4CTEO, TerminalSkills, arjun988; pins in the skill). Do differently: load web-3d for browser 3D and blender-3d for authored assets instead of improvising.

### Fixed
- **Registry completeness**: image-edition sources registered as S92-S94 (sources 91 -> 94, snapshot 2026-12-28); `catalog_version` refreshed to 2026-12-28.
- **Sitemap clean URLs**: sitemap now lists clean URLs instead of `.html` paths that redirected (308) under cleanUrls.
- **BOOTSTRAP tag truth**: v0.10.0 is tagged; only v0.9.1 was never tagged.

## 0.10.0 — 2026-12-27

### Added
- **Image-edition skill** (`agent-pack/.agents/skills/image-edition/SKILL.md`, mirror in `agent-pack/skills/`): identity-preserving image editing/generation — probe every source and name each input's role, brief as exact change + invariants (identity, height, style), smallest sufficient route (deterministic crop before generative redraw; real objects from real-photo cutouts), non-destructive versioned edits, pose-by-pose sets from the same base with a contact-sheet gate before announcing, screenshot-UI removal when framing photos, and verification by looking at the final image at 100% and at delivery size. Original ATLAS synthesis (CC BY 4.0) adapting credited MIT methods (kajisho5/imagemagick-skill, jlbauss/konrad image-editing, lovstudio/skills professional-portrait; sources and licenses in the skill's Sources & credits table). Catalog 62 -> 63 entries. The skill's sources are credited in-file, not yet registered in `sources/registry.md`. Do differently: load this skill for any image edit/generation task instead of improvising prompts; never declare an image done without looking at the final file.
- **Weekly research refresh** (sources re-verified 2026-12-27; snapshot 2026-12-23 -> 2026-12-27, sources 90 -> 91): Skills CLI v1.12.1 risk-tier security audit registered as S91 — non-interactive `add`/`update`/`use` blocks CRITICAL findings unless `-y`/`--bypass-audit`, lockfile `skills install` skips audits, universal `.agents/skills` + `skills migrate`; `protocols/skill-discovery.md` now states `-y` also bypasses the CRITICAL audit block. Catalog `find-skills` repinned 97dc068 -> cf40f6e (SKILL.md + MIT LICENSE read at pin; upstream hardened to require explicit confirmation and audit checks before installing). OpenSpec v2.4.2 note (Explore skill ~3,300 -> ~1,400 words; run `openspec update`) in `professions/projects-product.md`; MCP reference servers v2.10.0 advisory GHSA-wmqp-mjqx-wrvr (`mcp-server-git` credential leak in error messages; upgrade to 2026.12.25, Python 3.11+) in `professions/ai-agents.md`. Do differently: never pass `-y` to the Skills CLI without the user's explicit request — it now also disables a security block.

## 0.9.1 — 2026-12-25

### Added
- Live clock endpoint `GET /api/now` for web agents that do not know the date/time: computed at request time (server clock + IANA rules via Intl), returns UTC, local date/time, weekday, IANA timezone, UTC offset and country code only (derived from the requester's IP — for a web agent its host, not necessarily the user); `?tz=` overrides, `?format=text` for one line, `Cache-Control: no-store`, labeled UTC fallback instead of guessing. Bootstrap phrases, AGENTS.md and llms.txt point to it. No city or coordinates; the IP itself is neither stored nor returned.
- Five optional catalog entries, outside the recommended core (`playwright-cli` Microsoft Apache-2.0, `cloudflare-security-audit` Cloudflare MIT, `supabase-agent-skills` Supabase MIT, `web-quality-skills` Addy Osmani MIT, `gsap-skills` GreenSock MIT skills repo; licenses read at pinned refs on 2026-12-23; sources S86-S90). Catalog 57 -> 62 entries, sources 85 -> 90.

### Fixed
- Installer scope: catalog entries may declare `source_paths`; `atlas install` then copies only skill folders under those audited paths and refuses unaudited SKILL.md folders from the same tarball (repo-maintenance `.claude/` skills, `bench/` variants). The five new entries declare it.
- Stale claims: homepage spec no longer says unreleased / writes-to-disk none (installs write only on `atlas install`, pinned refs); HOW-IT-WORKS present count is 63 notes, with the 33-note measurement kept as dated history.
- Catalog descriptions translated to English; pt-BR trigger segments kept and marked `pt-BR:` (bilingual search triggers, intentional). Knowledge snapshot moved to 2026-12-23, the last source-review date (S86-S90 read that day).
- Ambiguity fixes: `/api/now` `country` documented as the requester's IP country, and "no server" claims qualified (the pack needs no server; the site hosts one stateless live-clock endpoint).

## 0.9.0 — 2026-12-22

First npm release since 0.7.9: 0.8.0 and 0.8.1 were never published to npm, so their changes ship here too.

**Behavior change:** ATLAS is no longer read-only. `atlas install` downloads third-party skills and writes them to disk; in the default `auto` mode it does not ask. Use `atlas config install-mode ask` or `catalog` to change that.

### Added
- **Install mode, chosen once**: the first interactive `atlas install` asks how installs should behave: `auto` installs without asking (recommended default), `ask` shows ids/repos/pinned refs/destination and waits for a yes (`--yes` skips), `catalog` never installs and only prints the entry. The choice is saved in `~/.config/atlas/config.json` (XDG-aware) and changeable anytime with `atlas config install-mode <auto|ask|catalog>`; `atlas config` shows the current mode. Non-interactive callers get auto. Preference respected, audit boundary unchanged: only pinned refs are ever fetched.
- **`atlas install`**: the catalog now installs for real. `atlas install <id>...` downloads each entry at its audited `pinned_ref` (exact reviewed commit, never latest HEAD), extracts it safely (path traversal refused, symlinks dropped, nothing executed), and copies its skill folders into `~/.agents/skills/` (`--dir` for another host folder, `--dry-run` to preview, `--force` to replace; existing copies are never overwritten silently). `atlas install --recommended` installs the core set: impeccable, ui-ux-pro-max, superpowers, ponytail, n8n-agent-skills (marked `recommended: true` in the catalog). ATLAS's own protocols/professions/skills already ship in the pack and report as included. Do differently: stop telling users to inspect-and-authorize each entry by hand; the pin is the audit boundary.
- Four /goal skills catalog entries (`goal-loop` davidondrej/skills, `goal-contract` aniketpanjwani/skills, `make-goal` vosslab/vosslab-skills, `goal-draft` Yeachan-Heo/oh-my-claudecode; all MIT read at pinned refs on 2026-12-22; sources S82-S85): persistent goal loops, evidence-checkable goal contracts, plan-to-outcome distillation, and evaluator-judged goal conditions. Catalog 53 -> 57 entries, sources 81 -> 85.

## 0.8.1 — 2026-12-21

### Fixed
- **CLI blind-test fixes** (fresh agent via `npx -p atlas-agent-pack atlas`, 2026-12-20): command hints now match how the copy was reached (npx form under npm/npx, real script path otherwise) instead of hardcoding `python3 bin/atlas.py`; `list`/`search` summaries no longer leak raw frontmatter (`description: "..."`, `title: "..."`) and truncate at word boundaries; unknown `--area` errors with the valid areas and exit 2 instead of silent "0 pack entries"; `--help` is a scannable command list and running with no arguments shows a first-step example; `mcp-config` under the npx cache resolves through `npx` with a warning instead of pointing into `~/.npm/_npx`; `skills find` ranks name matches first, shows match reasons, and cuts tangential description-only hits; Portuguese search gained `acessivel`/`accessible` synonyms so "landing page acessível" finds the accessibility content.

### Added
- n8n agent skills catalog entry (`n8n-agent-skills`, tmolavi/n8n-agent-skills, MIT read at pinned ref b95b940 on 2026-12-19; source S81): 16-skill router pack for designing, building, linting, debugging and operating n8n workflows. Catalog 52 -> 53 entries, sources 80 -> 81.
- Ponytail catalog entry (`ponytail`, DietrichGebert/ponytail, MIT read at pinned ref c018488 on 2026-12-20; source S80): 7-skill lazy-senior-dev pack (YAGNI, stdlib before custom code, native features before dependencies) with review/audit/debt companions. Catalog 51 -> 52 entries, sources 79 -> 80.

### Added
- **Skills over MCP** (`io.modelcontextprotocol/skills`, SEP-2640): skill-discovery protocol + ai-agents note on server-served skills and their security law (unsigned digest is not a safety boundary, manifest change voids approval, origin stays marked). Sources 77 -> 79 (S78 ext-skills Apache-2.0, S79 Postman/Claude Code GA). Pack version 0.8.0 (minor: new capability area), snapshot 2026-12-20.
- **npm distribution**: the pack is published as `atlas-agent-pack` (version
  matches `agent-pack/version.json`). The tarball ships `agent-pack/` plus thin
  Node wrappers (`atlas`, `atlas-mcp`) that run the existing Python CLI/MCP, so
  `npx -p atlas-agent-pack atlas …` or a global install works without cloning the repo.
  `scripts/check_npm_package.py` validates the manifest, builds the real
  tarball and smoke-tests CLI/MCP from it (wired as step 9/10 of
  `scripts/check_all.sh`). Process docs under `docs/superpowers/` stay out of
  the published site.
- Professional Standard protocol (`agent-pack/protocols/professional-standard.md`): owner's shipping standard distilled from https://github.com/lucsdevgg/professional-standard (S77, CC-BY-4.0; anti-algorithm method mankidev MIT). Catalog 50 -> 51 entries, sources 76 -> 77. Pack version 0.7.10.

- Anti-Algorithm skill adapted into the pack (MIT, credit mankidev):
  name the obvious default, escape through the specific.
- Site-launch protocol: technical checklist, proportional legal
  checklist, 10 named micro-transitions with reduced-motion rules
  (sources credited in the protocol).
- Privacy page for the site: no account, no server of its own,
  no telemetry, no analytics.
- Catalog 48 -> 50 entries. Pack version 0.7.9.

### Fixed
- **Reader-page review fixes**: the README screenshots embedded by the
  `read/` pages are published again (`.vercelignore` re-includes only
  `docs/screenshots/`), the Markdown renderer now allowlists link schemes
  (`javascript:`/`data:`/protocol-relative targets render as plain text),
  and the pt-BR README reader page is served as `lang="pt-BR"` with
  translated navigation. `check_site.py` now fails when a reader link
  resolves in the repo but would not be published. The README logo also
  keeps its declared 72px size on reader pages instead of filling the
  column (declared numeric image sizes are preserved; logo images without
  one are capped at 96px, screenshots stay full-width).
- **Site provenance can no longer diverge**: catalog cards and the credits
  table are both generated from `agent-pack/catalog/skills.json` by
  `scripts/build_site.py`. The credits table previously said the `motion`
  license was not verified while its card said MIT verified 2026-12-17.
- **Catalog findability**: text search over the catalog (combinable with the
  category filter), result count announced via `aria-live`, filter buttons
  expose `aria-pressed` and carry generated entry counts. The knowledge-note
  search now says plainly that it searches notes, not the catalog.
- **Readable documents**: `scripts/build_site.py` generates human-readable
  pages under `read/` for the Markdown documents the site links to, each
  with a back link and a raw-Markdown link. Agents keep using the raw files.
- **SEO basics**: `robots.txt`, `sitemap.xml` and JSON-LD structured data
  whose `softwareVersion` is injected from `agent-pack/version.json`.
- **Minimum label size**: no site font size below 12px; provenance metadata
  was set in 10px/11px type.
- **Repository root**: historical documents and the earlier PT-BR catalog
  moved to `docs/archive/` (old root paths no longer resolve). References,
  `.vercelignore`, `DEPLOY.md` and `scripts/publish.py` updated.
- **README parity**: `README.pt-BR.md` now carries the same sections as
  `README.md`.
- **First recorded host test**: a Muse agent (Meta) on Linux read the
  bootstrap and catalog from a local clone, ran the CLI and the full check
  suite on pack 0.7.8. Recorded in `COMPATIBILITY.md`; MCP and every other
  host stay DEMO.
- **Cache headers** in `vercel.json`: HTML revalidates, generated reader
  pages cache briefly with stale-while-revalidate, static assets cache for
  a day with stale-while-revalidate.

### What an agent should do differently
- Link humans to the `read/` pages and agents to the raw Markdown. Treat
  `docs/archive/` as provenance only. Nothing in the pack contract changed,
  so no version bump: this entry ships with the next release.

## 0.7.8 — 2026-12-18

### Changed
- **Contribute protocol** (`contribute-use-report.md`), idea by Lucas
  Gabriel: the use report is now presented at the **start** of
  non-trivial work, in one line of the initial summary, together with the
  token-economy practice (map first, load only what the task needs) — so
  the owner hears early that Atlas is designed to save their tokens and
  that an optional report may be offered at the end. Simple tasks get no
  ceremony and no mention.
- The end-of-project ask stays **one question only**, now stating the
  report is short and cheap in tokens: it reuses notes already produced,
  design target ~300–600 output tokens, with a 5-line micro-report when
  the budget is tight. Cheap is the claim, never free.
- Default report form is **anonymous about owner and project,
  identified by the declared model**: generalized task type, declared
  model as the platform presents it plus certainty (alta/baixa/não sei —
  never guess), platform/host, pack version, protocols/formations used,
  what helped, what confused or was missing, limits. Declared identity
  is explicitly not proven identity. The owner decides separately
  whether to send and whether to include the model name.
- Anonymization checklist added: no names, code, paths, secrets or
  personal data; generalize unique details; if the case stays
  identifiable even without names, warn the owner before sending.
- Cross-links with `token-economy.md` in both directions; index lines in
  root `AGENTS.md`, pack `AGENTS.md` and both `llms.txt` updated.
- Knowledge snapshot unchanged (2026-12-17): no sources were re-reviewed
  in this release.

### What an agent should do differently
- On non-trivial work, spend one line of your opening summary on token
  economy + the optional anonymous report. At delivery, ask once, offer
  the anonymous/model-identified form, and let the owner decide sending
  and model-name inclusion separately. Never ask twice, never guess
  which model you are.

## 0.7.7 — 2026-12-17

### Added
- **Skill-freshness protocol** (`skill-freshness.md`): a cataloged external is
  a dated pin, not a permanent truth. Four checks per entry (ref moved? license
  still the same? instruction surface changed? does the ATLAS synthesis still
  hold?), a drift table with the action for each case, evidence commands
  (`git ls-remote`, `gh api`, shallow clone), the catalog contract for
  `pinned_ref` / `pinned_at` / `license_verified` / `reverify_due` (default
  +90 days), and the rule that a passed `reverify_due` means *currentness
  unknown*. Freshness is never auto-updated or auto-installed; a failed check
  is recorded as `unverified (failed <date>)`.
- **Catalog entries** for `impeccable` (pbakaus/impeccable, Apache-2.0),
  `ui-ux-pro-max` (nextlevelbuilder/ui-ux-pro-max-skill, MIT) and
  `superpowers` (obra/superpowers, MIT). Each is pinned to the HEAD read on
  2026-12-17, with the license read from the `LICENSE` file at that ref.
  Catalog goes from 33 to 36 entries.
- **Apple/iOS catalog sweep (lote E)**: 12 external skills pinned to the HEAD
  read on 2026-12-17 (license read from `LICENSE`/`LICENSE.md` at that ref):
  `swiftui-pro` (twostraws/SwiftUI-Agent-Skill), `swift-concurrency`
  (AvdLee/Swift-Concurrency-Agent-Skill), `swiftdata-pro`
  (twostraws/SwiftData-Agent-Skill), `swift-testing-pro`
  (twostraws/Swift-Testing-Agent-Skill), `xcode-build-optimization`
  (AvdLee/Xcode-Build-Optimization-Agent-Skill), `ios-simulator-skill`
  (conorluddy/ios-simulator-skill), `app-store-review`
  (safaiyeh/app-store-review-skill), `apple-hig-skills`
  (CarlosZiegler/apple-hig-skills), `liquid-glass-skills`
  (YordiLorenzo/liquid-glass-skills), `ios-design-skills`
  (heyimjames/ios-design-skills), `ios-performance-skills`
  (Livsy90/iOS-Performance-Agent-Skills) and `apple-accessibility-skills`
  (rgmez/apple-accessibility-skills) — all MIT. Catalog goes from 36 to 48
  entries.
- **`find-skills` refreshed**: upstream HEAD moved from `d6a9216` to `97dc068`
  (2026-12-17); its description narrowed to skip ordinary how-to questions.
  Pin, dates, summary and trigger updated; MIT license re-read at the new ref.
- **Wiring**: both `AGENTS.md`, `atlas-consult` step 5, the `knowledge/index.md`
  intent table, both `llms.txt` and the catalog policy now route to the
  freshness protocol. `sources/registry.md` gains S58–S60 and removes
  `impeccable` from the failed-clone list (the clone succeeded; license read at
  the pin).

### Changed
- Root `AGENTS.md`, `BOOTSTRAP.md` and both `llms.txt` now state pack 0.7.7
  (they still said 0.7.4 and 0.7.6).
- CI: the Python 3.8 job runs on `ubuntu-22.04` because the current
  `ubuntu-latest` image no longer provides Python 3.8 through setup-python;
  the 3.8 grammar/compat check stays in the matrix.

### What an agent should do differently
- Before relying on a cataloged external skill, read `pinned_at` and
  `reverify_due`. Past due is a reason to check before claiming current
  behavior — not a reason to distrust it blindly, and never a reason to update
  it silently.
- For Apple/iOS work, start from the matching catalog entry: `swiftui-pro`,
  `swift-concurrency`, `swiftdata-pro`, `swift-testing-pro`,
  `xcode-build-optimization`, `ios-simulator-skill`, `app-store-review`,
  `apple-hig-skills`, `liquid-glass-skills`, `ios-design-skills`,
  `ios-performance-skills` or `apple-accessibility-skills`.

## 0.7.6 — 2026-12-17

### Added
- **Motion cinema protocol** (`motion-cinema.md`): professional motion
  graphics for Shorts/video without AI look — one visual idea at a time,
  nameable function, closed style system, semantic anchoring on the
  spoken word, real material as anchor, reading hold, visual silence,
  deterministic editable pieces. Reference mechanisms frame-by-frame
  (Vox highlight/document/map, Kurzgesagt stagger/idle/scale travel,
  Harris map flight, PolyMatter same-diagram compare, LEMMiNO scarcity,
  Bass/Cooper hold≥build, EFAP impact overlap) as mechanism study only,
  never identity. Visual proof required: storyboard pro-vs-AI,
  frame-a-frame and a real MP4 looked at with eyes (highlight sweep
  0→420ms settles and stops, measured 2026-12-17). Anti-slop gates:
  invented data = zero tolerance, illegible text, face/caption
  occlusion, functionless motion, non-editable piece, off-beat sync.
  Companion skill lucsdevgg/motion 1.1.0 (`references/shorts-motion.md`).

## 0.7.5 — 2026-12-17

### Added
- **Public APIs protocol** (`public-apis.md`): catalog by category with
  key class (none / optional / required / paid-approval) and the need
  each API serves — Brazil/public data (BrasilAPI, ViaCEP, IBGE),
  weather, finance, media/stock, utilities, dev prototyping, knowledge.
  No-key shortlist contributed by Micael San (garimpada pelo agente dele,
  Kirby) from the public-apis index, re-verified live 2026-12-17;
  key-required entries (Pixabay, Pexels, Unsplash, Freesound, KLIPY/GIPHY,
  Europeana) with limits/licenses from the GalaxyCut stock audit.
  Professional integration rules: no-key first, owner key only behind a
  server proxy (never in client code), cache before quota, fair
  per-person rate limiting with queue, named degradation, license and
  privacy checks, live smoke before claiming. Tenor marked do-not-use
  (closed 2026-06-30).

## 0.7.4 — 2026-12-17

### Added
- **Intake protocol** (`intake-optimized-question.md`): for open-ended
  work the agent reads the relevant protocols/formation first, returns
  ONE optimized question (bundled choices with options, recommended
  defaults, "you decide" escape), joins the answers, selects only the
  viable protocols and presents the plan. Simple tasks skip ceremony.
- **Own-design rule** in Design & UX formation (0.6.1): identity/theme
  belong to the owner and subject; Atlas is the quality bar, never the
  look — professional, not copy. Award-level galleries (Awwwards, CSS
  Design Awards, FWA, SiteInspire) as mechanism study only, never
  identity/assets. Animation-in-code libraries license-checked
  2026-12-17: GSAP (free standard license, not OSS), Motion/Anime.js/
  Lenis/Lottie/Rive runtimes (MIT), verify at point of use.

## 0.7.3 — 2026-12-17

### Added
- **Contribute protocol** (`contribute-use-report.md`): at project end the
  agent asks the owner once whether to contribute an Atlas use report;
  professional template (consultation manifest, evidence, limits, what to
  improve, honest attribution, no secrets/personal data); sending via
  GitHub issue template (new), copy-paste block, or `ATLAS-USE-REPORT.md`
  in the project — explicit consent before anything is sent, never
  automatic. No public email is defined, so none is invented.

## 0.7.2 — 2026-12-17

Rename verification (lucsdevgg everywhere live; legacy/ keeps historical
provenance only) + lessons from a real Atlas use report (Pesquisador
Profissional de Produtos, 2026-12-16) + December 2026 skills research.

### Added
- **Provenance & attribution protocol**: copy-ready consultation manifest
  (pack/formation version, canonical URL, commit/hash, date, license),
  attribution labels (Atlas principle / owner decision / own implementation
  / future proposal), pre-registered evaluation rubric, and measured
  accessibility evidence rules. Atlas is guidance, never certification.
- **December 2026 skills sources** (credited, license-checked, synthesis
  only): obra/superpowers (MIT), addyosmani/agent-skills (MIT),
  pbakaus/impeccable (Apache-2.0), OthmanAdi/planning-with-files (MIT),
  anthropics/skills (per-skill license), trailofbits/skills (CC-BY-SA-4.0,
  share-alike caution). Portable != safe: read SKILL.md and scripts first.

### Changed
- Verification protocol: rubric-before-evaluation and numeric
  accessibility measurement added to the evidence gate.
- Design & UX formation: measured accessibility checklist (contrast
  numbers both themes, keyboard/focus, screen reader, zoom) — a comment
  saying "contrast" is not proof.

## 0.7.1 — 2026-12-13

Weekly-research + stillpoint cold-test release. Knowledge snapshot moves
to 2026-12-13 (sources S45–S46 reviewed that date). Catalog unchanged
(28 entries); registered sources 44 → 46.

### Added
- **Agent Plugins / Interoperable Context:** source registry S45 (Agent
  Plugins specification 1.0.0 — `plugin.json` + optional `skills/` and
  `mcp.json`, exactly two portable component types) and S46
  (Interoperable Context letter, 7 Dec 2026 — convergence signal, no spec
  of its own). Notes in `professions/ai-agents.md` and
  `protocols/skill-discovery.md`: portable ≠ safe; audit scripts and
  `mcp.json` before installing, approval for MCP servers is explicit.
- **Walk one real cycle** (`protocols/verification-and-evals.md`,
  echoed in `professions/testing-qa.md`): a long-loop app is proven by
  one complete cycle against the real data source, not the author's
  fixture.
- **Silent callback/timer checklist** (verification protocol): GTK/Qt/
  Tk/Electron failure modes — swallowed exceptions, return-value
  contracts, object lifetime, thread affinity, blocked loop, lifecycle
  throttling — plus a visible heartbeat as proof.
- **Open question survives context reset:** handoff template and
  awareness protocol now carry the unanswered owner question verbatim
  (options, default, when asked); never assume the answer, never re-ask
  as new.
- **Owner's complaint = reproduction step** (testing-qa principle 11):
  reproduce the owner's exact steps on the real thing before explaining
  or answering from code reading.
- **Migration between versions** (BOOTSTRAP update path): apply skipped
  changelog entries in order; deprecations already in force; open
  questions carried across.
- **Proportionality for one-file tasks** (AGENTS law 6): read the file,
  verify the change, skip the full ritual.
- **Identity/authorship + owner-patterns laws** (AGENTS laws 8–9): repo
  owner ≠ requester ≠ target-machine person; match the owner's standing
  patterns (pt-BR README, branding per surface, plain-text links).
- **pt-BR search synonyms** for the new vocabulary (ciclo, temporizador,
  reclamação, migração, identidade, autoria, dono, silencioso, pacote,
  interoperável, pergunta aberta, retorno→callback) in CLI and site demo.

### What to do differently
- Treat plugin packages as untrusted until audited, MCP entries included.
- Prove loop apps with one real cycle; turn owner complaints into
  reproduction steps first; carry open questions through every handoff.
- Updating a copy: read every changelog entry between versions, in order.

## 0.7.0 — 2026-12-12

The token-economy release: how an agent locates itself without reading
everything, and what compact agent-to-agent wording can and cannot do.
Knowledge snapshot stays 2026-12-12 — the new sources (registry S30–S44)
were reviewed that same date. Catalog grows 26 → 28 entries.

### Added
- **Token-economy protocol** `agent-pack/protocols/token-economy.md`
  (atlas-mapa-primeiro): map first, layer budgets (L0 map ≤1,500 tok,
  L1 index line ≤40, L2 protocol body ≤5,000, L3 references 0 until
  opened, handoff ≤2,000, exploration ≤6 searches + 3 excerpt reads),
  12 numbered rules, project-map format, layered summaries, excerpt vs
  whole file, compact handoff format, claim→evidence checklist,
  cache-stable prefix. Budgets are ATLAS design anchored in cited sources
  (Anthropic context engineering, Chroma context rot, Aider repo map,
  Agent Skills progressive disclosure, llms.txt), not measured savings.
- **Atlas Compact** `agent-pack/protocols/atlas-compact.md`: optional
  compact notation — telegraphic English + lean Markdown, fixed handoff
  fields, dictionary of ≤20 stable abbreviations, compressed tabular data
  (CSV/Markdown-table; JSON+schema intact for machines), AC-Lite profile
  for weak models, use/never-use rules. Honest verdict included: there is
  no magic agent language; invented symbols do not help and break weak
  models. Never with the owner — final answers stay normal Portuguese.
  Adoption per host/model only after A/B on total realized cost
  (≥15% saving, no success drop, 10–20 real tasks); until then DEMO.
- Catalog: 2 new `protocol` entries (`token-economy`, `atlas-compact`);
  bilingual search synonyms for economia/compacta/língua/notação/mapa
  (CLI and site demo); AGENTS.md, pack AGENTS.md, knowledge index,
  BOOTSTRAP.md and llms.txt (root + pack) route to both; site Method
  section now shows nine procedures; handoff template carries the budget
  and compact-field pointer; source registry S30–S44.

### What to do differently
- Arriving cold anywhere: read the map, pick one protocol by trigger,
  search before reading, excerpt before whole file — and report instead
  of exploring past the budget.
- Agent-to-agent text may go compact only under the Atlas Compact rules;
  anything to Lucas stays normal Portuguese, and no host claims compact
  savings without the A/B measurement.

## 0.6.0 — 2026-12-12

The professions release: ATLAS is now trained in every category. Knowledge
snapshot moved to 2026-12-12 (profession sources reviewed this date).

### Added
- **13 professional formation files** in `agent-pack/professions/` — Design &
  UX; Code & Engineering; Projects & Product; Research; Writing &
  Communication; Data; Security; Testing & QA; DevOps & Deploy; AI & Agents;
  Business & Marketing; Media, Video & 3D; Accessibility & Performance.
  Each is an original synthesis (CC BY 4.0) adapted from the best open skills,
  official guides and big-company references, with every source credited in
  the file: principles, standards with numbers, anti-patterns, workflow,
  verification checklist, when to load / not load, pt-BR summary.
- Catalog kind `profession` with 13 entries; site Professions section and
  catalog filter; bilingual search indexes the formation files (area
  `profession`); AGENTS.md and llms.txt route to them.

### What to do differently
- Before a category task, load the one matching formation file — not all 13 —
  and prove the deliverable with its verification checklist.

## 0.5.0 — 2026-12-12

The reference-home release: one obvious entry for every agent, awareness
protocol, complete catalog, bilingual search. Knowledge snapshot unchanged
(2026-12-05; sources were not re-reviewed in this release).

### Added
- **Single entry:** root `AGENTS.md` is now the visiting-agent bootstrap
  (≤200 lines: entry order, laws, reading index, trust boundary), with the
  maintainer rules kept in a compact final section. Thin pointers:
  `CLAUDE.md` (`@AGENTS.md`), `GEMINI.md`, `.github/muse-instructions.md`.
- `BOOTSTRAP.md`: copy-paste phrase (pt-BR + EN) with raw link, version
  check, ≤5-line comprehension summary, stop-without-access rule, per-host
  snippets, no-web minimal block, and the pack update path.
- `llms.txt` at repo/site root and inside the pack: prioritized index for
  agents pointed at a link.
- **Awareness protocol** `agent-pack/protocols/agent-awareness.md`:
  capability inventory, state/handoff, budget, stop/escalation — with
  fill-in templates in `agent-pack/templates/`.
- `COMPATIBILITY.md`: dated per-harness matrix. Every host remains **DEMO**
  (no reproducible host test recorded yet) — now stated in one place.
- This changelog; release procedure updated in `RELEASE.md`.

### Changed
- **Catalog is complete:** ATLAS's own skills (`atlas-consult`,
  `atlas-web-studio`) and the awareness protocol are catalog entries.
  External entries carry `pinned_ref` (upstream commit observed 2026-12-12),
  `license_verified` and `reverify_due` dates. Pinning records what was
  looked at; it does not re-verify a license.
- **Search understands Portuguese and the note body:** Unicode/accent-folded
  tokenization, pt-BR stopwords, curated pt↔en synonyms
  (verificação→verification, acessibilidade→accessibility,
  conscientização→awareness, …), and body terms indexed as
  `body_keywords`. CLI, live-scan fallback and site demo share the rules.
  Skill search uses the same normalization (no more substring noise).
- Skill descriptions rewritten as what/when/when-not with pt-BR triggers;
  frontmatter versions aligned to the pack version.
- Evidence gate is now a stated law in the bootstrap, with a
  claim→evidence table in the verification protocol.
- `mcp-config` emits an absolute server path by default (hosts that ignore
  `cwd` work); `--relative` opts into the portable form.
- Site: landing serves the entry (bootstrap section with copyable phrase,
  llms.txt link), honest status seal, eight CLI commands listed as eight,
  version/snapshot injected from `version.json` instead of typed by hand.

### Fixed
- `verify` no longer requires the generated index (live-scan fallback is
  the documented behavior); malformed index data falls back to scanning
  instead of crashing.
- `read` by suffix: exact id/path wins; ambiguous suffixes error with the
  candidate list instead of silently reading the first match.
- Index freshness check no longer rewrites the index in place
  (`build_knowledge_index.py --check`).
- Historical root documents carry an archive banner; they are not rules.

### Do differently
- Point agents at `AGENTS.md`/`BOOTSTRAP.md`, not at the site or pack folder.
- If you copied the pack into a project: replace the pack folder, re-merge
  `AGENTS.md` guidance, run `python3 agent-pack/bin/atlas.py verify`.

## 0.4.0 — 2026-12-05

Local read-only runtime + optional stdio MCP + modular Web Studio skill and
knowledge. Snapshot 2026-12-05. (Pre-changelog release; summarized from
`agent-pack/README.md`.)
