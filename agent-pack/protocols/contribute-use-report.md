# Contribute — Atlas Use Report

> Resumo pt-BR: em projeto não-trivial, o agente avisa no começo (uma
> linha) que trabalha com economia de tokens e que, no fim, pode oferecer
> um relato curto e anônimo de uso. Ao terminar, pergunta uma vez só.
> Nada é enviado sem consentimento explícito. Qualquer agente consegue:
> GitHub, bloco copiável ou arquivo no projeto.

Atlas improves from real use reports (first: Pesquisador Profissional de
Produtos, 2026-12-16). This protocol makes asking, writing and sending
one a standard, consent-first step — for any agent type, with or without
GitHub, tokens or web access. The default report is **anonymous about the
owner and the project, identified by the declared model**: over time that
shows which models actually benefit from Atlas and where each one trips,
without exposing anyone. Idea: Lucas Gabriel (2026-12-18).

## Atlas start sheet — ask once at start, never nag

Idea: Lucas Gabriel (2026-12-29). On the **first Atlas start in a
conversation**, bundle this short sheet into the initial summary as one
message. Never ask the questions one by one and never block reversible
work on the answers. Simple/small tasks get no ceremony at all.

> Atlas start sheet (optional — reply with only the letter sequence,
> e.g. `ABSS`, or "skip" / just give me the task and I'll proceed):
> 1. Skill installs: A) auto, audited pinned catalog only [default]
>    B) ask me first  C) catalog only, never install
> 2. Language: A) same as yours [default]  B) English  C) pt-BR
> 3. At the end, may I draft a short anonymous use report for your
>    approval before anything is sent? S) yes, draft only  N) no [default]
> 4. If S: may I attach these answers to that report?
>    S) yes  N) no [default]
> Example: `ABSS` = ask before installs, English, draft report, attach
> answers. Spaces are optional (`A B S S` works too).
> Nothing is pre-filled from your accounts, files, location or memory,
> and nothing is sent without you seeing the exact text and saying yes.

Rules:

- **Letters only is enough.** Accept a case-insensitive sequence with
  or without spaces (`ABSS`, `A B S S`); fewer than four letters means
  defaults for the rest. Never ask the user to retype answers as words.
- **Skip is complete.** "skip", silence, or replying with only the task
  means defaults; proceed and never re-ask, remind, or mention the sheet
  again unless the user raises it. No deadline, countdown, expiry or
  pressure — answers and changes are accepted at any time.
- **No auto-filled personal data.** Fields start blank; never infer
  answers from accounts, memory, files, git identity, IP, location,
  timezone or the live clock. Record only what the user typed, and only
  in a config store they already approved; otherwise session-only.
- **Consent is separate.** Drafting a report and attaching these answers
  to it each need their own explicit yes; silence/skip = no. Joined
  answers follow the anonymization checklist below, and the exact final
  text is shown before anything is sent or published.

## Present it at the start (one line, non-trivial work only)

Atlas already saves the owner tokens by design — map first, load only
what the task needs (`token-economy.md`). Say so up front, together with
the optional end-of-project report, so neither comes as a surprise. In
the initial summary (at most 5 lines) of a **non-trivial** project, one
of those lines may be, in the owner's language, e.g.:

> "Trabalho com a economia de tokens do Atlas (mapa primeiro, carrego só
> o necessário). No fim, se você quiser, monto um relato curto e anônimo
> de como foi usar o Atlas aqui — opcional, você decide, sem pressão."

Rules: one line, once, no sales pitch. **Simple/small tasks get no
ceremony** — do not mention it at all (proportionality wins). Mentioning
it at the start is not consent and creates no obligation; the decision
stays at the end, with the owner.

## The ask (end of project, once)

When a project that consulted Atlas reaches delivery/handoff, ask the
owner once, in their language, e.g.:

> "Quer contribuir com o Atlas? Posso montar um relato curto e anônimo
> de como ele foi usado aqui — o que ajudou, limites e o que melhorar.
> É barato em tokens: reutilizo as notas que já produzi, sem reler o
> projeto. Você decide se envia, por onde, e se inclui o nome do modelo.
> Nada sai sem seu OK."

Rules: ask once, never nag; a "no" ends it; never send without that
explicit OK; silence is not consent. This is the **only** ask — the
anonymous/model-identified form lives inside this protocol, never as a
second question. The owner decides two things separately: (1) send or
not; (2) include the declared model name or not. But make the OK the
only work the owner does: the agent writes the full report itself, picks
the best available channel, shows the report (or a short summary with
the full text attached), and on one clear "pode mandar" sends it
autonomously — the owner never fills a form by hand when the agent can
send.

### Cheap by design (token economy applies to the report too)

The report reuses notes and the consultation manifest already produced
during the work — no re-reading the project, no new research, no extra
tool calls just to write it. Design target: **~300–600 output tokens**
[design, not a measurement]. If the budget is tight, offer the 5-line
micro-report instead (model/host, pack version, what helped, what
confused, one improvement). Never promise zero cost — cheap is the
claim, free is not.

## Report template — anonymous, identified by declared model

Default form. Copy, fill, keep honest:

```md
# Relato de uso do Atlas (anônimo)
Data: YYYY-MM-DD · Tipo de tarefa: <generalizado, ex. "editor de vídeo">
Modelo declarado: <como a plataforma apresenta> · Certeza: alta/baixa/não sei
Plataforma/host: <ex. DeepAI, Claude Code, harness próprio>
Pack version: <agent-pack/version.json>
Protocolos/formações usados: <nomes>

## Como ajudou (com evidência)
- Decisão/critério que mudou por causa do Atlas

## O que confundiu ou faltou
- Lacuna, confusão ou protocolo que faltou, com exemplo generalizado

## Limites e o que não prova
- Sem comparação controlada, o ganho é qualitativo; Atlas não certifica
```

**Declared identity is not proven identity.** The model field records
what the platform presented and how sure the agent is — never guess: an
agent that does not know writes "não sei". A wrong name poisons the
data; an honest "não sei" is useful data. The owner may also choose to
send the report without the model name at all.

If the owner prefers a named report (project identified, fuller
manifest with versions/URLs/hashes, honest attribution), that is their
choice to make explicitly — the anonymous form above is the default
offer, not a downgrade to apologize for.

### Anonymization checklist (before showing it to the owner)

- [ ] No owner name, project name, repo, company or person names.
- [ ] No code, file paths, URLs of private work, secrets, tokens, keys
      or personal data. Describe, don't paste.
- [ ] Task type generalized ("editor de vídeo", not the product name);
      numbers rounded/generalized when exact figures would identify.
- [ ] Unique details scrubbed: a one-of-a-kind case identifies the owner
      even without names. If it stays identifiable after scrubbing, warn
      the owner before sending and let them decide.
- [ ] Versions named are the ones actually consulted; evidence separated
      from opinion; never a certification claim.

## Sending channels (agent picks best available, owner just approves)

1. **GitHub issue (preferred, works for anyone with an account):**
   https://github.com/lucsdevgg/atlas/issues/new/choose — pick the
   "Atlas use report" template. Collaborators may instead open a PR
   adding the report under `docs/use-reports/`.
2. **Copy-paste block (no GitHub/token needed):** hand the owner the
   filled template as one copyable block; they paste it wherever they
   already talk to the Atlas owner (chat, issue, message).
3. **File in the project (offline agents):** save as
   `ATLAS-USE-REPORT.md` in the project root and tell the owner it is
   there to send later. This is the fallback when nothing can be sent.
4. **Site form:** https://atlas-lg.vercel.app links the same GitHub
   issue template; there is no separate backend form, so nothing is
   collected silently.
5. **Email:** only if a public address is defined in this repository —
   currently none is, so do not invent one; use channels 1–3.

## After sending

Record in the project where/when it was sent (issue URL or "handed to
owner"), so the next agent does not ask or send twice.
