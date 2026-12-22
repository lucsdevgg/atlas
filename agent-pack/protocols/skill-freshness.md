# Skill Freshness — pinned refs, re-verification, drift

Load when a task will rely on a cataloged external skill, when installing or
recommending one, or when an entry's `reverify_due` has passed. The catalog is
a set of dated pins, not a shelf of permanent truths.

## The law

1. **A pin records what was reviewed, not what upstream is today.** The entry
   stays usable past `reverify_due`, but it stops being evidence: label it
   *currentness unknown* until re-checked.
2. **Four checks make an entry fresh**, in this order: the ref moved or not;
   the license still says the same thing; the instruction surface changed
   (`SKILL.md`, `plugin.json`, hooks, scripts); the ATLAS synthesis built on it
   is still true.
3. **A new `pinned_ref` alone is bookkeeping, not freshness.** If the
   guidance changed, the sentence that credits it changes too.
4. **Never auto-update or auto-install.** Updating a pin changes what the pack
   asserts and what an agent may run; propose it with evidence and let the
   owner approve. A pin move is not permission to execute upstream code.
5. **A failed check is a result.** Write `unverified (failed <date>)`; never
   write "current", and never cite a version you could not read.

## When to check

| Moment | Depth | Cost |
|---|---|---|
| Session start, task will use a cataloged skill | read `pinned_at` / `reverify_due` in `../catalog/skills.json` only | seconds, no network |
| Entry is past due, or the task depends on exact upstream behavior | compare upstream HEAD with `git ls-remote`; read upstream `CHANGELOG`/releases since `pinned_at` | one HTTP call |
| Making a behavior claim, copying, or installing | shallow clone at HEAD; read `LICENSE` and `SKILL.md`; diff against what ATLAS credits | a clone |
| Scheduled sweep (quarterly, or on `reverify_due`) | all external entries, one pass | batch |

Stars, install counts and popularity are not freshness evidence and not
quality evidence. A moving HEAD is not a defect by itself.

## Classify the drift, then act

| Drift | Action |
|---|---|
| Ref unchanged; inside `reverify_due` | Nothing. Do not re-date a pin you did not re-check. |
| Ref moved, guidance unchanged | Bump `pinned_ref`, `pinned_at`, `reverify_due`; one CHANGELOG line. |
| Ref moved, guidance changed inside what the synthesis covers | Bump the pin and the dates; correct the affected sentence(s); CHANGELOG line naming the behavior change. |
| Ref moved, guidance changed in a way the synthesis contradicts | Do not bump quietly: mark the affected claim, rewrite the synthesis, then bump. If rewriting is out of scope, record the contradiction and say so. |
| License changed or license file removed | Stop. Set `license` to `unknown — NOT VERIFIED`, drop redistribution/copy claims, and flag the entry for the owner. |
| Upstream archived, deleted, renamed, or moved to a fork | Mark the entry deprecated in `license`/`risk`, name the successor if one is verified, CHANGELOG line. |
| Clone or network check fails | Record `unverified (failed <date>)` in the review note; keep the old pin; do not claim it is current. |

## Evidence commands

```bash
# Did the ref move? (no clone)
git ls-remote https://github.com/<owner>/<repo> HEAD

# License and liveness as GitHub reports them
gh api repos/<owner>/<repo> --jq '{license:.license.spdx_id,pushed:.pushed_at,archived}'

# What actually changed, at the pin
git clone --depth 1 https://github.com/<owner>/<repo>.git /tmp/up-<name>
git -C /tmp/up-<name> log -1 --format='%H %ad %s' --date=short
git -C /tmp/up-<name> diff <old-pinned_ref>..HEAD --stat   # needs both refs
```

Record the command, the date, and the result in the same note that changes the
pin. A date without a command is a claim without evidence.

## Catalog contract (external entries)

- Required: `id`, `name`, `title`, `kind`, `source_url`, `license`, `risk`,
  `install_hint` (enforced by `scripts/validate_agent_pack.py`).
- Freshness: `pinned_ref` (full 40-char SHA at which the license and
  `SKILL.md` were read), `pinned_at`, `license_verified`, `reverify_due`
  (default `pinned_at` + 90 days).
- `license` must state the file it was read from and the date, or say
  `unknown — NOT VERIFIED`. Never infer a license from a marketplace listing.
- Local ATLAS entries (`protocol`, `atlas-skill`, `profession`) have no pin:
  their freshness is the pack version itself.

## What this protocol does not do

- It does not execute, update, or endorse upstream code. Installing happens
  only through `atlas install`, at the pinned ref recorded here.
- It does not override a deliberate owner pin (an older ref kept on purpose):
  record the reason in `license` or the CHANGELOG instead of "fixing" it.
- It does not make a passing check a quality verdict. Fresh means "we looked at
  this ref, on this date"; quality still needs the assessment in
  `skill-discovery.md` and the gates in `verification-and-evals.md`.
