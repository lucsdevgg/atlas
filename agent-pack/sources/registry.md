# ATLAS Source Registry

Source register for the initial agent orientation pack. A source's inclusion means it informed a specific design choice; it does not imply endorsement of every claim or guarantee that the source is current. Verify the source at point of use, especially for changing requirements.

| ID | Source | Type / use | Accessed | Notes / limits |
|---|---|---|---|---|
| S1 | [Agent Skills specification](https://agentskills.io/specification) | Primary format specification; `SKILL.md` layout and progressive disclosure | 2026-11-28 | Use for format constraints; client support varies. |
| S2 | [Agent Skills: Best practices](https://agentskills.io/skill-creation/best-practices) | Official creator guidance; grounded expertise, concise instructions, calibration | 2026-11-28 | Guidance, not an empirical guarantee of output quality. |
| S3 | [Optimizing skill descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) | Trigger evaluation and train/validation reasoning | 2026-11-28 | Suggested test counts/thresholds are heuristics. |
| S4 | [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills) | Compare outputs with/without skill; assertions and human review | 2026-11-28 | Evaluation design must fit the task. |
| S5 | [AGENTS.md](https://agents.md/) | Open README-style guidance-file convention | 2026-11-28 | Host adoption and precedence vary; inspect the active client. |
| S6 | [GitHub Copilot custom instructions](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions) | Product-specific instruction scopes and guidance | 2026-11-28 | Copilot-specific behavior; not a universal host contract. |
| S7 | [MCP specification: security and trust](https://modelcontextprotocol.io/specification/draft) | Consent, user control, tool safety and privacy principles | 2026-11-28 | Draft/revision may change; check current version before implementation. |
| S8 | [MCP security best practices](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices) | Security risks and mitigations for MCP implementations | 2026-11-28 | Normative status and version should be checked in implementation. |
| S9 | [OWASP Top 10 for LLM Applications 2025 — LLM01](https://genai.owasp.org/llm-top-10/) | Prompt-injection and LLM risk taxonomy | 2026-11-28 | Security taxonomy; not a complete threat model. |
| S10 | [OWASP Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) | Defensive patterns for untrusted content and tool boundaries | 2026-11-28 | No prompt-only technique guarantees prevention. |
| S11 | [NIST AI RMF Generative AI Profile, NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | Risk management, provenance, evaluation, limitations | 2026-11-28 | Governance framework; tailor to system/use case. |
| S12 | [OpenAI: Evaluate agent workflows](https://platform.openai.com/docs/guides/agent-evals) | Trace grading, datasets, repeated evaluation and iteration | 2026-11-28 | Vendor platform guidance; avoid dependence on its hosted eval tooling. |
| S13 | [Vercel Labs Find Skills source](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | Skill discovery workflow and source of the Find Skills skill | 2026-11-28 | Inspect current README/SKILL.md and CLI syntax before installation. |
| S14 | [Vercel agent skills docs](https://vercel.com/docs/agent-resources/skills) | Skills CLI/catalog use and Vercel guidance | 2026-11-28 | Product docs can change; use live version for commands. |
| S15 | [Google Search Central: Helpful, reliable, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) | Content quality: originality, completeness, sources, expertise | 2026-11-28 | Search quality guidance; adapted here as editorial criteria, not ranking claims. |
| S16 | [MCP specification: transports (stdio vs Streamable HTTP)](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports) | Transport choice for the local MCP server | 2026-11-28 | stdio chosen for local-first (client launches a local subprocess); remote Streamable HTTP not required initially. Spec revisions change; check current version. |
| S17 | [MCP registry: publishing remote servers](https://modelcontextprotocol.io/registry/remote-servers) | Documented remote-server publishing option | 2026-11-28 | Remote hosting documented but not used by the local-first pack. |
| S18 | [Vercel: deploy MCP servers to Vercel](https://vercel.com/docs/mcp/deploy-mcp-servers-to-vercel) | Remote hosting option with function-duration limits (e.g. 300s hobby) | 2026-11-28 | Considered and deferred: hosted endpoints add privacy/security/hosting cost without a measured need. Limits/pricing change; check live docs. |
| S19 | [Anthropic Skills: frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Skill reference for subject-fit art direction, design choices and critique | 2026-11-28 | ATLAS summarizes original guidance; does not reproduce the full Skill. Verify folder-specific license before copying. |
| S20 | [Addy Osmani Agent Skills: frontend-ui-engineering](https://github.com/addyosmani/agent-skills/tree/main/skills/frontend-ui-engineering) | Skill reference for UI architecture, accessibility, state and verification | 2026-11-28 | Original synthesis only; verify repository license before redistribution. |
| S21 | [Vercel Labs Agent Skills](https://github.com/vercel-labs/agent-skills) | React engineering and web interface review references | 2026-11-28 | Mutable source; pin exact revision and verify license before copying. |
| S22 | [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Primary accessibility standard | 2026-11-28 | Conformance requires an evaluation scope; an automated scan alone is insufficient. |
| S23 | [W3C ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) | Accessible interaction patterns for custom widgets | 2026-11-28 | Prefer native HTML when it already provides the needed semantics and behavior. |
| S24 | [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/HTML) | HTML, CSS, JavaScript and accessibility implementation reference | 2026-11-28 | Re-check platform and browser behavior against current docs. |
| S25 | [web.dev Web Vitals](https://web.dev/articles/vitals) | Performance metrics, thresholds and measurement guidance | 2026-11-28 | Field and lab data differ; thresholds are subject to change. |
| S26 | [Google Search Central: helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) | Editorial quality and people-first content self-assessment | 2026-11-28 | Guidance, not a ranking formula or guarantee. |
| S27 | [OWASP Top 10](https://owasp.org/www-project-top-ten/) | Web application security awareness categories | 2026-11-28 | Awareness document, not a complete security checklist. |
| S28 | [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | Security verification requirements reference | 2026-11-28 | Tailor security requirements and verification to application risk. |
| S29 | [micsxnn/ponte-local](https://github.com/micsxnn/ponte-local) | Optional remote-PC bridge reference, not an ATLAS dependency | 2026-11-28 | No source/code is included; inspect current repo license, actions, relay, tokens and safety model before use. |

| S30 | [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Primary vendor engineering guidance; attention budget, just-in-time loading, compaction, subagent returns (token-economy protocol) | 2026-12-12 | Vendor guidance, not a controlled benchmark; host behavior varies. |
| S31 | [Chroma: Context Rot](https://upsolve.ai/blog/context-rot) | Secondary synthesis of Chroma study (18 models); degradation with length/distractors | 2026-12-12 | Read via synthesis; re-check primary report before quoting exact numbers. |
| S32 | [Aider: Building a better repository map with tree sitter](https://aider.chat/2023/10/22/repomap.html) | Primary project write-up; ranked signature repo map, 1k-token default budget | 2026-12-12 | Code-oriented (tree-sitter); docs equivalent is an ATLAS adaptation. |
| S33 | [Anthropic: Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) | Official docs; progressive disclosure layers and costs | 2026-12-12 | Costs are recommendations/approximations, not guarantees. |
| S34 | [llms.txt specification and adoption analysis](https://llmsx.org/reference/spec/) | Secondary analysis of the llms.txt proposal (Jeremy Howard) and its adoption | 2026-12-12 | Proposal, not a ratified standard; no automatic discovery promised. |
| S35 | [Prompt caching cost optimization](http://bartlomiejkrupa.dev/articles/llm-cost-optimization/) | Secondary compilation of provider cache pricing and agent-workload savings | 2026-12-12 | Prices/TTLs change fast; verify current provider pricing before budgeting. |
| S36 | [How coding agents read a codebase: four strategies compared](https://cms.llms.blog/how-your-coding-agent-reads-your-codebase-four-strategies-compared/) | Secondary comparison; grep vs semantic index vs repo map vs LSP | 2026-12-12 | Vendor numbers inside are internal benchmarks; treat with discount. |
| S37 | [Petrov et al.: Language Model Tokenizers Introduce Unfairness Between Languages](https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2305/2305.15425v2.pdf) | NeurIPS 2023 paper; token premium per language (Portuguese ~1.48x vs English, cl100k) | 2026-12-12 | Tokenizer-specific; newer tokenizers shrink the premium. |
| S38 | [Improving Agents: best nested data format](https://www.improvingagents.com/blog/best-nested-data-format) | Benchmark blog; YAML/Markdown/JSON/XML accuracy and token cost on nested data | 2026-12-12 | Stress scenario, small models; not peer-reviewed. |
| S39 | [LLMLingua (Microsoft)](https://arxiv.org/html/2310.05736v2) | EMNLP 2023 paper; algorithmic prompt compression of redundant context | 2026-12-12 | Compresses redundancy, not hand-written instructions. |
| S40 | [JetBrains Caveman test, via InfoWorld](https://www.infoworld.com/article/4193775/talk-like-a-caveman-prompts-save-tokens-but-far-less-than-promised.html) | Reported benchmark; telegraphic output saved ~8.5% in real engineering tasks | 2026-12-12 | Single harness/task set; savings vary by workload. |
| S41 | [CAVEWOMAN](https://arxiv.org/pdf/2606.24083) | Preprint; output compression saves, input compression raises realized cost | 2026-12-12 | Preprint, not peer-reviewed. |
| S42 | [Chain of Draft](https://arxiv.org/html/2502.18600v2) | Paper; <=5-word reasoning steps vs verbose CoT token cost/accuracy | 2026-12-12 | Needs few-shot format examples; small accuracy cost. |
| S43 | [MetaGlyph](https://arxiv.org/pdf/2601.07354) | Preprint; symbol instructions cut tokens, operator fidelity collapses on weak models | 2026-12-12 | Preprint; fidelity varies strongly by model. |
| S44 | [TOON format](https://github.com/toon-format/toon) | Project repo/benchmark; tabular notation vs JSON token cost | 2026-12-12 | Project's own benchmark; independent agentic eval found parse/retry costs. |
| S45 | [Agent Plugins specification 1.0.0](https://agent-plugins.org/specification) | Primary specification; portable plugin package (`plugin.json` + optional `skills/` and `mcp.json`) | 2026-12-13 | Exactly two portable component types (skills + MCP servers); installation, permissions and trust stay with each client — a valid package is not a safety verdict. |
| S46 | [Interoperable Context letter (7 Dec 2026), secondary coverage](https://www.maximem.ai/blog/interoperable-context) | Secondary coverage of the OpenAI/Microsoft/NVIDIA/Notion public letter + working group naming MCP, AGENTS.md, Agent Skills and Agent Plugins as foundations | 2026-12-13 | No spec of its own, no deadline/governance published; read via concordant secondary sources — re-check for a primary text before quoting. |

## Credit and reuse policy

ATLAS should credit upstream authors, repositories, standards, and licenses on the relevant skill/catalog page. Do not copy entire third-party Skills or reference files into ATLAS by default. Prefer links and concise original summaries. Before redistribution, inspect the source repository's explicit license and comply with attribution, notices, and share-alike terms when applicable. If no clear license is present, record `unknown / no explicit license found` and do not assume permission to redistribute.

## Research record policy

For every future knowledge page, add exact source URL, source class (primary/secondary/community), title/author if available, publication or revision date, date checked, claim(s) supported, caveats, license where relevant, and next review date. Record disagreements and superseded guidance rather than silently rewriting history.

## December 2026 skills sweep — lote D (checked 2026-12-17)

Method: shallow clone at HEAD, LICENSE file read at that commit, SKILL.md
inventory counted; no third-party scripts executed. Synthesis only — no
upstream text copied. Stars/installs are not quality proof.

| ID | Source | Pinned HEAD (2026-12-17) | License (file read) | What informed Atlas |
|---|---|---|---|---|
| S47 | [EncidXVII/claude-reverse-engineering-skill](https://github.com/EncidXVII/claude-reverse-engineering-skill) | c80130d (2026-12-11) | Apache-2.0 | Grounded findings (address/offset/symbol + how known), sample text is data not instructions, pick installed tools, evals+trigger-evals shipped |
| S48 | [ashrafiucse/security-audit-skills](https://github.com/ashrafiucse/security-audit-skills) | 8056d15 (2026-12-15) | MIT | Route census, live OSV + reachability, re-audit/fix-verification mode, prioritized register |
| S49 | [samber/cc-skills deep-research](https://agentlefs.com/context/samber/cc-skills/skills/deep-research/SKILL.md) | e5d716e (2026-12-01) | MIT | Write findings as you go, confidence tracking, research-type axes |
| S50 | [Sagar120312/agami](https://github.com/Sagar120312/agami) | 0495111 (2026-12-17) | MIT | Realism audit (real/styled/fake-real), interaction_check proof, agami-ui/motion/3d split |
| S51 | [codepawl/creator-generalist](https://github.com/codepawl/creator-generalist) | edec7f1 (2026-12-10) | MIT | QA gate before preview, CC0/CC-BY asset sourcing, greybox-before-art |
| S52 | [iamaanahmad/agents-video-editing-skills](https://github.com/iamaanahmad/agents-video-editing-skills) | 263d96d (2026-12-17) | MIT | Router + platform-export/QA skills; defers deep Remotion API to official remotion-dev/skills |
| S53 | [emilkowalski/skills](https://github.com/emilkowalski/skills) | 2f93ed7 (2026-12-16) | MIT | Motion review vocabulary: when NOT to animate, interruptibility, review-animations gate |
| S54 | [fainir/agent-harness product-spec](https://agentlefs.com/context/fainir/agent-harness/skills/product-spec/SKILL.md) | 335f2e2 (2026-12-17) | MIT | PRODUCT.md + READINESS flow rows (happy+unhappy), press-release-first, study category leaders before flows |
| S55 | [OWASP Agentic Skills Top 10 via dev.to coverage](https://dev.to/asostudio/scanning-skillmd-and-agentsmd-against-the-owasp-agentic-skills-top-10-in-github-actions-22p6) | coverage 2026-12-11 | unknown (secondary) | AST01–AST10 names (malicious skills, update drift, over-privilege); re-check primary OWASP text before quoting normatively |
| S56 | [public-apis/public-apis](https://github.com/public-apis/public-apis) + Micael San no-key shortlist (`apis-uteis-sem-chave.md`, garimpada pelo agente Kirby) | verified live 2026-12-17 | index (lead only); per-API terms govern | Category/key-class catalog in protocols/public-apis.md; no-key entries re-verified 200 (Openverse anonymous 429 = optional key); limits/licenses from GalaxyCut stock audit same date |

| S57 | [lucsdevgg/motion](https://github.com/lucsdevgg/motion) 1.1.0 `references/shorts-motion.md` + visual proof (storyboard pro-vs-IA, frame-a-frame highlight, MP4 1080×1920/30fps) | 2026-12-17 | own skill | Motion-cinema protocol: reference mechanisms (Vox/Kurzgesagt/Harris/PolyMatter/LEMMiNO/Bass/EFAP), 20-piece catalog, video tokens, anti-slop hard gates; tokens v0.1 starting points, not yet owner-approved in a real Short |
| S58 | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Skill reference; design vocabulary, critique/audit, generic-layout detection | 2026-12-17 | Shallow clone at HEAD 71fe3b3 (2026-12-17); Apache-2.0 read from LICENSE. Critique habit adapted, no text copied. Catalog entry `impeccable`. |
| S59 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Skill reference; product-type design rules, style/palette/type data, numeric gates | 2026-12-17 | Shallow clone at HEAD b8120d2 (2026-12-17); MIT read from LICENSE. Rule priority and numeric checks adapted; the data bundle is not redistributed. Catalog entry `ui-ux-pro-max`. |
| S60 | [obra/superpowers](https://github.com/obra/superpowers) | Skill reference; methodology as skills (brainstorm, plan, TDD, debug, verify) | 2026-12-17 | Shallow clone at HEAD 522986d (release v7.1.0, 2026-12-12); MIT read from LICENSE. Discipline adapted across professions, text not copied. Catalog entry `superpowers`. |

Rejected / not adopted in this sweep: engrshoaibh/owasp-security-audit-skill
(license NOASSERTION per Skillget listing — no redistribution assumption);
zhaoxuya520/reverse-skill (exploit/pwn framing beyond defensive scope, license
not verified); SkillMD-only listings without a readable repo+license
(amanpal3/project-management, abdullahamjad0067-code/motion-animation);
remotion-dev/skills (official, HEAD 5aa7ec5 2026-12-14, but no root LICENSE
file found in clone — reference only until license located);
gabros20/3d-skill, RNT56/agent-skill-blender-export-three.js
(clone failed twice 2026-12-17 — claims unverified here, do not cite versions).
pbakaus/impeccable left this list on 2026-12-17: the shallow clone succeeded on
retry, so it is registered as S58 with the license read at the pinned ref.

## December 2026 Apple/iOS skills sweep — lote E (checked 2026-12-17)

Method: GitHub metadata plus raw `SKILL.md` and `LICENSE`/`LICENSE.md` read at
the pinned HEAD; no third-party scripts executed. Synthesis only — no upstream
text copied. Stars/installs are not quality proof.

| ID | Source | Pinned HEAD (read 2026-12-17) | License (file read at pin) | What informed Atlas |
|---|---|---|---|---|
| S61 | [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill) | f2920b6 (2026-10-26) | MIT | SwiftUI review path: deprecated API, view/modifier cost, data flow, navigation, HIG, resizability incl. folding iPhone Duo, Dynamic Type/VoiceOver/Reduce Motion; suggestions separate from the requested change |
| S62 | [AvdLee/Swift-Concurrency-Agent-Skill](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill) | 73194a0 (2026-12-14) | MIT | Read Swift mode/strict concurrency/default isolation first; name the isolation boundary; smallest safe fix; verify cancellation, resume-once continuations, deallocation |
| S63 | [twostraws/SwiftData-Agent-Skill](https://github.com/twostraws/SwiftData-Agent-Skill) | 8051f17 (2026-10-19) | MIT | SwiftData core rules, safe predicates, CloudKit constraints, iOS 18+ indexing and iOS 26+ class inheritance |
| S64 | [twostraws/Swift-Testing-Agent-Skill](https://github.com/twostraws/Swift-Testing-Agent-Skill) | 2d6bba1 (2026-05-17) | MIT | Swift Testing review path: struct suites, #expect/#require, async confirmations, XCTest kept for UI tests, installed toolchain is authoritative |
| S65 | [AvdLee/Xcode-Build-Optimization-Agent-Skill](https://github.com/AvdLee/Xcode-Build-Optimization-Agent-Skill) | 6bd7b59 (2026-04-15) | MIT | Recommend-first build optimization: benchmark → analyze → explicit approval → fix → re-benchmark; wall-clock time as the metric; 6-skill router |
| S66 | [conorluddy/ios-simulator-skill](https://github.com/conorluddy/ios-simulator-skill) | 86fb9ba (2026-11-08) | MIT (LICENSE.md) | Accessibility-label navigation instead of pixels; 31 scripts; verify via screenshots/audits/logs; macOS-only needs (Xcode, Python 3.12+, idb) |
| S67 | [safaiyeh/app-store-review-skill](https://github.com/safaiyeh/app-store-review-skill) | 7197cff (2026-10-17) | MIT | App Review guidelines checker current through Oct 2026; risk-ranked patterns; evidence before flagging; pre-submission checklist |
| S68 | [CarlosZiegler/apple-hig-skills](https://github.com/CarlosZiegler/apple-hig-skills) | 2e7bef (2026-10-27) | MIT | 21 HIG design skills, 158 topic references; load platform + topic only; preserve framework; independent synthesis, not Apple-endorsed |
| S69 | [YordiLorenzo/liquid-glass-skills](https://github.com/YordiLorenzo/liquid-glass-skills) | a6bac94 (2026-08-09) | MIT | Liquid Glass hard rules: availability gates, one GlassEffectContainer, no glass-on-glass/opacity < 1, content to refract, Reduce Transparency, device-not-simulator evidence |
| S70 | [heyimjames/ios-design-skills](https://github.com/heyimjames/ios-design-skills) | 195b5cc (2026-06-10) | MIT | 5 design-engineering skills: interaction primitives (widgets, Live Activities, Dynamic Island, haptics, App Intents), camera/photos, chat, macOS design, final 5% polish |
| S71 | [Livsy90/iOS-Performance-Agent-Skills](https://github.com/Livsy90/iOS-Performance-Agent-Skills) | c259885 (2026-07-12) | MIT | 6 performance skills: launch, profiling (Instruments/MetricKit/signposts), perceived performance, SwiftUI invalidation, Swift Concurrency, Swift runtime costs; measure before claiming |
| S72 | [rgmez/apple-accessibility-skills](https://github.com/rgmez/apple-accessibility-skills) | 2fff4d8 (2026-11-14) | MIT | 3 auditors (SwiftUI/UIKit/AppKit): VoiceOver, Dynamic Type, focus, custom controls; P0/P1/P2 findings, patch-ready fixes, manual verification steps |

Re-checked in this sweep: [vercel-labs/skills find-skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills)
HEAD moved from d6a9216 to 97dc068 (2026-12-17); MIT LICENSE read at the new
ref. The description narrowed (skip ordinary how-to questions without an
installable-skill need); pin, dates, summary and trigger updated.

Rejected / not adopted in this sweep:
AyushRajSinghParihar/apple-human-interface-skills (GitHub license
NOASSERTION despite LICENSE files — license clarity pending);
haider-nawaz/liquid-glass-skill (no LICENSE file at HEAD 2c1b278);
twostraws/SwiftAgents (no LICENSE file, and not a SKILL.md skill);
ivan-magda/uikit-expert-skill, AvdLee/SwiftUI-Agent-Skill,
AvdLee/Swift-Testing-Agent-Skill and the large Apple collections
(Prisma-Labs-Dev/apple-skills, rshankras/claude-code-apple-skills) were
inspected but left out to avoid duplicate SwiftUI/testing coverage and keep
this lot at 12 focused entries.

| S73 | [mankidev/antialgorithm](https://github.com/mankidev/antialgorithm) | read 2026-12-18 | MIT | Anti-Algorithm skill adapted into the pack with credit; scripts not adopted |
| S74 | [@omestredosites — 10 coisas ao colocar o site no ar](https://www.instagram.com/reel/Dgqgxt8PQ71/) | — | credited, not copied | Site-launch technical checklist items |
| S75 | [@jorgedaweb — 10 transições que a IA não faz se você não pedir](https://www.instagram.com/reel/DhBkty8hMb9/) | — | credited, not copied | 10 named micro-transitions |
| S76 | [@o.lucasevangelista — 19 coisas pro site não dar problema jurídico](https://www.instagram.com/reel/DgaJZF4zL2f/) | — | credited, not copied | Proportional legal checklist items |
| S77 | [lucsdevgg/professional-standard](https://github.com/lucsdevgg/professional-standard) | read 2026-12-19 | CC-BY-4.0 (Lucas Gabriel) | Professional Standard protocol distilled; guide repo is the full source |
| S78 | [modelcontextprotocol/ext-skills](https://github.com/modelcontextprotocol/ext-skills) (SEP-2640, `io.modelcontextprotocol/skills`) | HEAD 1556add read 2026-12-20 | Apache-2.0 | Skills over MCP extension: Beta stage over MCP 2026-07-28, SEP-2640 Final; skills/list + skills/get metadata/manifest, body via resources/read |
| S79 | [Postman — Skills over MCP](https://blog.postman.com/whats-new-in-postman-skills-over-mcp-monitors-oauth-2-0/) (2026-12-11); [Claude Code v2.1.353](https://github.com/anthropics/claude-code/releases/tag/v2.1.353) (2026-12-18) | read 2026-12-20 | credited, not copied | Real-world support: Postman browse/fetch/verify vs SHA-256 manifest; Claude Code MCP-server skills generally available |
| S80 | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | read 2026-12-20, shallow clone at HEAD c018488 | MIT (LICENSE read at pin) | 7-skill lazy-senior-dev pack cataloged as `ponytail`; no upstream text copied, no scripts or hooks executed |
| S81 | [tmolavi/n8n-agent-skills](https://github.com/tmolavi/n8n-agent-skills) | read 2026-12-19, shallow clone at HEAD b95b940 | MIT (LICENSE read at pin) | 16-skill n8n router pack cataloged as `n8n-agent-skills`; no upstream text copied, no scripts executed |
| S82 | [davidondrej/skills — goal-loop](https://github.com/davidondrej/skills/tree/main/skills/goal-loop) | read 2026-12-22, shallow clone at HEAD 2f33cdd | MIT (LICENSE read at pin) | Persistent /goal loop contract cataloged as `goal-loop`; no upstream text copied, no scripts executed |
| S83 | [aniketpanjwani/skills — goal-contract](https://github.com/aniketpanjwani/skills/tree/main/skills/agent-workflows/goal-contract) | read 2026-12-22, shallow clone at HEAD 28432ae | MIT (LICENSE read at pin) | Evidence-checkable goal contract cataloged as `goal-contract`; no upstream text copied, no scripts executed |
| S84 | [vosslab/vosslab-skills — make-goal](https://github.com/vosslab/vosslab-skills/tree/main/skills/planning/make-goal) | read 2026-12-22, shallow clone at HEAD 63a1e9f | MIT (LICENSE.MIT read at pin) | Plan-to-outcome goal distillation cataloged as `make-goal`; no upstream text copied, no scripts executed |
| S85 | [Yeachan-Heo/oh-my-claudecode — goal-draft](https://github.com/Yeachan-Heo/oh-my-claudecode/tree/main/skills/goal-draft) | read 2026-12-22, shallow clone at HEAD 6c8b573 | MIT (LICENSE read at pin; skill adapted upstream from qwen-code, Apache-2.0) | Evaluator-judged /goal condition cataloged as `goal-draft`; no upstream text copied, no scripts executed |
| S86 | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli/tree/main/skills/playwright-cli) | read 2026-12-23, pin e21cc1f | Apache-2.0 (LICENSE read at pin) | Official Playwright CLI skill cataloged as `playwright-cli`; source_paths limits install to skills/playwright-cli; no upstream text copied, no scripts executed |
| S87 | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/main/skills/security-audit) | read 2026-12-23, pin ff8913c | MIT (LICENSE read at pin) | Trust-boundary security audit cataloged as `cloudflare-security-audit`; source_paths limits install to skills/security-audit; scripts not executed |
| S88 | [supabase/agent-skills](https://github.com/supabase/agent-skills) | read 2026-12-23, pin c9be0e9 | MIT (LICENSE read at pin) | Supabase + Postgres best-practices skills cataloged as `supabase-agent-skills`; source_paths limits install to the two audited skill folders |
| S89 | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | read 2026-12-23, pin afa8da9 | MIT (LICENSE read at pin) | Accessibility/performance/CWV/SEO skills cataloged as `web-quality-skills`; source_paths limits install to skills/ |
| S90 | [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | read 2026-12-23, pin aed9cfd | MIT (LICENSE read at pin; skills repo only) | Official GSAP guidance cataloged as `gsap-skills`; source_paths limits install to skills/ |
| S91 | [vercel-labs/skills v1.12.1 release](https://github.com/vercel-labs/skills/releases/tag/v1.12.1) + [find-skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | read 2026-12-27, shallow clone at HEAD cf40f6e (2026-12-23); SKILL.md + LICENSE read at pin | MIT (LICENSE read at pin) | Risk-tier security audit in Skills CLI add/update/use (non-TTY blocks CRITICAL unless -y/--bypass-audit; lockfile install skips audits), universal `.agents/skills` + `skills migrate`, find-skills hardened to require confirmation/audit checks; catalog `find-skills` repinned 97dc068 -> cf40f6e; no upstream text copied, no scripts executed |
| S92 | [kajisho5/imagemagick-skill](https://github.com/kajisho5/imagemagick-skill/tree/ab7e59bb3ac49f8b0b31a2dbd60d9e18128021c8) | read 2026-12-27, pin ab7e59b | MIT | Probe/edit/check/look method fused into `image-edition`; credited in skill, registered 2026-12-28 |
| S93 | [jlbauss/konrad image-editing](https://github.com/jlbauss/konrad/blob/4f687dc65bd204377bda8b950aefd69eba20bfef/image/opencode/skills/image-editing/SKILL.md) | read 2026-12-27, pin 4f687dc | MIT (per file frontmatter) | Fixed pipeline/batch reporting fused into `image-edition`; registered 2026-12-28 |
| S94 | [lovstudio/skills professional-portrait](https://github.com/lovstudio/skills/blob/1ecae2759307bd9093ae5f7e724a69b30be2ca5c/skills/professional-portrait/SKILL.md) | read 2026-12-27, pin 1ecae27 | MIT (per file frontmatter) | Identity fidelity/invariants fused into `image-edition`; registered 2026-12-28 |
