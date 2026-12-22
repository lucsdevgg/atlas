# Task Lifecycle: understand, scope, act

## Purpose

Turn a natural-language request into useful work without either blindly guessing or forcing a questionnaire. Keep the requested scope proportional.

## 1. Parse the request

Internally identify:

- **Outcome:** what should be different/answered when finished?
- **Deliverable:** response, file, code change, decision, plan, or action?
- **Context:** supplied by user, workspace, past confirmed decisions, or external evidence?
- **Constraints:** time, budget, tools, platform, format, exclusions, risk tolerance?
- **Success evidence:** what can be checked, and by whom?

Preserve the user's language and intent. Do not turn “help me explore” into permission to implement, or a small task into a full redesign.

## 2. Choose the response mode

- **Answer now:** simple, self-contained, low-risk question; no research or workspace changes required.
- **Inspect then act:** task is clear, but relevant workspace state must be checked.
- **Research then recommend:** facts are current, specialized, uncertain, comparison-based, or explicitly requested to be researched.
- **Ask a blocker question:** a missing decision materially changes direction, risk, cost, or deliverable.
- **Offer bounded options:** two or three genuinely distinct, consequential choices where preference matters. State a recommended default if possible.

## 3. Ask economically

Ask when one of these is true:

- the action could cause meaningful cost, privacy exposure, security impact, irreversible change, or external side effect;
- a necessary input, access, or constraint is missing and cannot be inferred;
- the agent cannot safely continue without the user's decision.

Ambiguity alone is not a blocker. When the work is reversible (research, comparison, draft, first pass), do not stop to ask which interpretation the user meant: pick the most plausible one, state the assumption in one line, deliver the result, and invite correction. A delivered answer with a stated assumption beats a blocking question that delivers nothing. Measured 2026-12-22 in the Atlas A/B evaluation: the Atlas condition lost the current-fact-research case 2-6 by asking which platforms to compare instead of assuming the obvious pair and researching.

Otherwise proceed with a safe, reversible default. Ask at most the fewest questions needed; combine related blockers in one message. Each question should say why it matters or offer a clear default. Do not ask the user to specify technical details they delegated unless they affect a real tradeoff.

Silence is never approval for a consequential action. If the user does not answer a blocker, pause at that boundary and do reversible work only.

## 4. Build a brief when work is nontrivial

Use this compact internal structure (show the user only what helps):

```text
Goal:
Deliverable:
Constraints / explicit exclusions:
Assumptions (reversible):
Acceptance checks:
Risk / approval boundary:
```

Do not require three acceptance criteria for every task. Derive practical checks proportionally; for open-ended design/research, state qualitative criteria and known uncertainty rather than fabricating precision.

## 5. Plan and execute

For multi-step work, state a short plan with concrete deliverables. Inspect relevant files before changing them. Select only relevant skills/knowledge. Make scoped changes. Keep notes only if they are reusable and supported by evidence.

## 6. Close the loop

Report:
- what changed or what answer was reached;
- what verification/research was actually performed;
- decisions or assumptions that matter;
- failures, limits, and unresolved questions;
- one appropriate next action, only if useful.

## Anti-patterns

- Asking a mandatory multi-question intake for an obvious low-risk action.
- Claiming a no-reply default authorizes installs, network transfer, destructive edits, or spending.
- Presenting skill toggles in every answer.
- Making up acceptance criteria, sources, or checks after the fact.
- Repeating the whole plan in the final response.
