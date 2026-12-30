# Deploying the ATLAS site

The site is fully static: HTML, CSS and JavaScript in one file, plus the
`agent-pack/` folder and `agent-pack.zip`. Any static host works. The site
itself has no build step; the one build step in `vercel.json` only zips
`agent-pack/` into `agent-pack.zip` at deploy time (the zip is gitignored,
never committed — without that step `/agent-pack.zip` 404s).

## Current deployment (2026-12-30)

| | |
|---|---|
| Repository | https://github.com/lucsdevgg/atlas |
| Live site | https://atlas-lg.vercel.app |

The Vercel project `lukepalys-projects/atlas` is connected to
`lucsdevgg/atlas` (main = Production) since 2026-12-30: pushing to `main`
auto-deploys, and the buildCommand generates `agent-pack.zip`.

### What was verified on the live host

- `/` returns 200 and serves the real page (not a Vercel login screen).
- `/agent-pack.zip` returns `application/zip` (prove it after every deploy:
  `python3 scripts/smoke_production_zip.py` — no skip mode).
- `/agent-pack/version.json` reports the current pack version.
- `.md` files are served as `text/markdown`, so browsers display them instead
  of downloading.

### Note: `vercel.json` only applies to git/CLI deploys

Deployments created through the REST API **ignore `vercel.json`** — including
the zip-generating buildCommand. Use the git integration (current setup) or
the Vercel CLI, which read the file.

## 1. Before deploying

Run the suite and make sure it is green:

```bash
python3 scripts/build_agent_pack.py
bash scripts/check_all.sh
```

If you changed `agent-pack/catalog/skills.json`, run
`python3 scripts/build_site.py` first. CI enforces it.

## 2. Publish these paths

```
index.html
agent-pack.zip
agent-pack/**            (needed: the site links into it)
```

Do **not** publish `.git/`, `docs/`, or `scripts/`. Historical documents and
the old PT-BR catalog live in `docs/archive/` and stay out of the deployment.

## 3. Origin, canonical and social preview

Already configured for the current deployment:

```html
<link rel="canonical" href="https://atlas-lg.vercel.app/">
<meta property="og:image" content="https://atlas-lg.vercel.app/assets/social-preview.png">
```

`assets/social-preview.png` is 1200×630, the size social crawlers expect.
`scripts/check_site.py` verifies that the image exists **and** is not excluded
by `.vercelignore` — a preview image inside an ignored folder 404s for every
crawler and the repo card stays blank.

Changing the domain means updating three places: `canonical`, `og:url`,
`og:image`/`twitter:image`. The suite fails if `og:image` breaks.

### GitHub repository card

The README starts with `assets/social-preview.png`, so a visitor sees it
immediately. GitHub's *social preview* (the card shown when the repo is shared
on social media) is a separate setting with **no public API**: it must be
uploaded by hand at
`Settings -> General -> Social preview -> Upload an image`.
Use the same `assets/social-preview.png`.

## 4. Dot-directories: the one real hosting risk

`agent-pack/.agents/skills/` contains dot-directories. Most static hosts
**skip dotfiles by default**. The site does not link there: it links to
`agent-pack/skills/...`, a generated mirror created by
`scripts/sync_skill_mirror.py`.

Verify after deploying:

```bash
curl -I https://YOUR-DOMAIN/agent-pack/skills/atlas-web-studio/SKILL.md   # expect 200
curl -I https://YOUR-DOMAIN/agent-pack.zip                               # expect 200
```

If `/agent-pack/skills/` 404s, check whether your host ignores a directory
name for another reason and adjust `firebase.json` / `vercel.json` / `_headers`
accordingly.

### Firebase Hosting note

Firebase Hosting ignores files matching `**/.*` unless `ignore` is overridden.
If you deploy to Firebase, the mirror already avoids the issue for linked
files, but the *downloaded zip* still contains `.agents/` — which is correct,
because the pack needs the real paths once extracted.

## 5. Deploying again

Push to `main` on GitHub: the Vercel git integration auto-deploys Production
and the buildCommand regenerates `agent-pack.zip`. Then prove it:
`python3 scripts/smoke_production_zip.py`. Do not deploy through the Vercel
REST API — it ignores `vercel.json`, buildCommand included, and the zip
404s again. (`scripts/push_via_api.py` remains as a fallback for pushing
history through the GitHub REST API from environments where git networking
is broken.)

## 6. Reference configuration

Firebase Hosting (`firebase.json`), kept out of the repo root so the repo stays
host-agnostic:

```json
{
  "hosting": {
    "public": ".",
    "ignore": ["firebase.json", "**/.*", "**/node_modules/**", "docs/**", "scripts/**"],
    "headers": [
      { "source": "/agent-pack.zip", "headers": [{ "key": "Content-Type", "value": "application/zip" }] },
      { "source": "**/*.@(md|json)", "headers": [{ "key": "Content-Type", "value": "text/plain; charset=utf-8" }] }
    ]
  }
}
```

Serving `.md` as `text/plain` matters: browsers otherwise download or mangle
the module pages the site links to.

## 7. What is still not verified

Production deploy from `main` is verified live (site, llms.txt, OG image and
`/agent-pack.zip` smoke, 2026-12-30). Still not verified: rendering in a
real browser/screen reader on real devices — `check_all.sh` is static
analysis plus local checks, and its browser step SKIPs without WebKitGTK.
