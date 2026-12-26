# Launch Protocol: Putting a Site Live Without Trouble

A practical, proportional checklist for launching a website well — technically
discoverable, legally honest for what the site actually does, and polished in
the small interactions people feel. It is written for a static site like
Atlas (atlas-lg.vercel.app: no accounts, no server of its own — static pages plus one stateless live-clock endpoint — no telemetry),
but each item says when it applies, so the same protocol scales to sites that
do more.

Rule of thumb: **check everything, add only what the site's real behaviour
requires.** A launch checklist is not a licence to add trackers, banners, or
legal pages the site does not need.

---

## 1. Technical checklist

### Discoverability files

- [ ] **`robots.txt`** exists at the site root, allows the pages that should
      be indexed, and points to the sitemap. Never use it to "hide" sensitive
      pages — it is a request to crawlers, not access control.
- [ ] **`sitemap.xml`** exists at the site root, lists the canonical public
      URLs, and is regenerated (or updated) whenever pages are added, moved,
      or removed. No dead URLs, no duplicates, no private pages.
- [ ] **`llms.txt`** exists at the site root: a short, plain-text/Markdown
      summary of what the site is, who it is for, and links to its key pages,
      so AI assistants and agents can understand and cite it correctly. Keep
      it factual and in sync with the real site — it is a summary, not
      marketing copy, and it must not promise features that do not exist.

### Page metadata

- [ ] Every page has a unique, descriptive **`<title>`** that says what the
      page is, in the page's own language, without keyword stuffing.
- [ ] Every page has a **meta description**: one or two honest sentences a
      person can judge from a search result. If a page cannot be described
      honestly in two sentences, the page itself is probably unclear.
- [ ] Canonical URLs are consistent (one address per page; redirects for the
      rest), headings follow a logical order, and images that carry meaning
      have alternative text.

### Speed

- [ ] Pages load fast on a mid-range phone on a real mobile connection, not
      just on the developer's machine. Test with throttling.
- [ ] Images are sized for how they are displayed and compressed; fonts are
      subset or system fonts where possible; JavaScript is only what the page
      needs.
- [ ] No layout jumps while loading: reserve space for images, embeds, and
      late-loading blocks so content does not move under the reader's finger.
- [ ] Speed is checked again after every launch, not only before the first
      one — regressions creep in one "small" addition at a time.

### Domain

- [ ] **Clean public URL, always.** The address handed over is short,
      clean, and sayable. Never deliver a team-suffixed, preview, or hash
      URL (e.g. `project-<team>-projects.vercel.app`) as the public link.
      If the ideal name is taken, claim a short clean alias (e.g.
      `project-lg.vercel.app`) or a custom domain before announcing, and
      point canonical, sitemap, and robots at that clean address. An ugly
      link means the launch is not done.
- [ ] A **custom domain** is a deliberate owner decision, not an automatic
      step. A platform subdomain (such as `*.vercel.app`) is fine to launch
      on only when it is that clean, short address; move to a custom domain
      when the project needs a stable, memorable, ownable address — and
      then set up redirects from the old address so existing links keep
      working.
- [ ] HTTPS works everywhere, the `www`/non-`www` choice is made once, and
      the other variant redirects to it.

### Search Console and Analytics — the owner's decision

- [ ] **Search Console** (or the equivalent webmaster tool) is low-risk and
      usually worth connecting: it shows how search engines see the site and
      flags indexing problems. It observes search engines, not visitors.
- [ ] **Analytics is the site owner's decision, never a default.** Adding it
      means collecting visitor data, which then requires a privacy notice
      that says so, possibly a cookie notice, and a real reason to look at
      the numbers. A site that collects nothing — like Atlas today — should
      not add analytics just because a checklist mentions it. If the owner
      later chooses analytics, update the privacy page *before* switching it
      on, and prefer a privacy-respecting setup (no cross-site tracking,
      minimal retention).

### Final technical pass before announcing

- [ ] Open the live site (not the preview) on a phone and a desktop; click
      every main link; check that external links go where they claim to go.
      Confirm the address you hand over is the clean canonical one — not a
      team-suffixed, preview, or hash URL.
- [ ] Verify `robots.txt`, `sitemap.xml`, and `llms.txt` are reachable at
      the live address and describe the live site.
- [ ] Check the page title and description as they would appear in a search
      result or a shared link.

---

## 2. Legal checklist, proportional to what the site does

This section is a practical checklist, not legal advice. The principle is
proportionality: the more a site collects, hosts, or sells, the more it owes
its visitors in writing. A static site with no accounts owes honesty, not a
forty-page contract.

- [ ] **Privacy notice — always.** Every site should have a short, honest
      privacy page that matches its real behaviour: what is collected, why,
      and what is not collected. If nothing is collected, say exactly that,
      plainly, and do not copy a template that claims otherwise. Update it
      whenever behaviour changes, before the change goes live.
- [ ] **Terms of use — when there is something to agree to.** Terms become
      necessary when the site has **accounts**, accepts **uploads**, or hosts
      **third-party media or user content**: who may use it, what users may
      not post, who owns uploaded content, and how accounts/content can be
      removed. A read-only static site with none of these usually does not
      need terms; adding them anyway creates obligations nobody reads.
- [ ] **Cookie notice — only with tracking.** A cookie banner is required by
      the *tracking*, not by the website. If the site sets no tracking or
      advertising cookies, do not show a banner "just in case" — it trains
      visitors to click through warnings that matter elsewhere. If tracking
      is added later, the notice (and a real choice, where the law requires
      consent) must arrive with it, not after it.
- [ ] **Accessibility.** Text has sufficient **contrast** against its
      background; everything interactive is reachable and usable by
      **keyboard** alone, with a visible focus indicator; meaning is never
      carried by colour alone; images that inform have alternative text.
      Accessibility is part of "the site works", not an extra feature.
- [ ] **Image and media rights.** Only publish images, video, music, and
      text the project has the right to use: its own work, properly licensed
      material, or material whose licence terms (including attribution) are
      followed. "Found on the internet" is not a licence. Keep a note of
      where each asset came from.
- [ ] **No fake reviews or fake proof.** Never publish invented testimonials,
      ratings, user counts, or endorsements. If social proof is shown, it is
      real, attributable, and current — or it is not shown.
- [ ] **Company/owner data — when applicable.** If the site represents a
      company or sells something, publish the identification the law of its
      market requires (legal name, registration/tax ID, contact channel).
      A personal, non-commercial project should still offer a truthful way
      to reach its owner where that is appropriate, without inventing a
      company that does not exist.
- [ ] **Local laws.** Check the rules where the site's owner and its audience
      actually are — privacy/data-protection law, consumer rules if anything
      is sold, and sector rules if the content touches health, finance, or
      children. When in doubt on a point that carries real risk, ask a local
      professional instead of copying another site's pages.

---

## 3. Catalogue: ten nameable micro-transitions

Small animations earn their place when they explain something: what changed,
where it came from, or that the action worked. Each transition below has a
name (so a team can ask for it in one phrase), its function, and its rule for
`prefers-reduced-motion`. The general rule stands behind all of them: **when
the visitor asks for reduced motion, meaning stays, movement goes** — replace
travel, bounce, and morphing with an instant change or a short opacity fade,
and never hide information behind an animation that no longer plays.

### 1. The Stretching Toggle
- **Function:** a switch whose knob stretches toward the other side before
  settling, making the on/off change feel physical and unmistakable.
- **Reduced motion:** the knob moves instantly to its new position; the
  on/off state is still shown by position, label, and colour — never by the
  animation alone.

### 2. Hold to Confirm
- **Function:** for destructive or irreversible actions, the visitor presses
  and holds while a fill grows; releasing early cancels. It prevents
  accidental taps better than a second dialog, and shows the commitment
  building.
- **Reduced motion:** keep the hold and its duration (it is a safety
  mechanism, not decoration), but show progress as a plain filling bar or
  percentage without pulsing, scaling, or shaking.

### 3. The Magnetic Button
- **Function:** a primary button that leans slightly toward the cursor as it
  approaches, signalling "this is the main action" and making it feel alive.
  Desktop pointer only; subtle enough never to move the click target away.
- **Reduced motion:** the button stays exactly in place. Hover is shown by
  colour or underline only, and the button never moves on touch devices.

### 4. The Sliding Navbar
- **Function:** the navigation bar slides away while scrolling down to give
  content room, and slides back the moment the visitor scrolls up, so
  navigation is always one small gesture away.
- **Reduced motion:** the bar appears and disappears without sliding — or
  simply stays fixed. It must never be unreachable because an animation was
  suppressed.

### 5. The Loading Skeleton
- **Function:** grey placeholder shapes in the layout of the coming content,
  so the page feels fast, nothing jumps when content arrives, and the
  visitor knows what kind of thing is loading.
- **Reduced motion:** show the same static placeholders without the shimmer
  sweep; if loading is long, add a plain text status ("Loading…") that
  assistive technology can announce.

### 6. The Button That Becomes Progress
- **Function:** after a tap, the button itself morphs into a progress
  indicator and then into a success state, keeping the visitor's eyes on the
  exact spot they acted and preventing double submissions.
- **Reduced motion:** no morphing or spinning; the button label changes in
  place ("Sending…" → "Sent ✓") with at most a brief opacity fade, and it
  stays disabled until the action finishes.

### 7. The Menu Born from Its Button
- **Function:** a menu that grows out of the button that opened it, so the
  visitor sees where it came from and where it will return to when closed.
  Spatial origin is the explanation.
- **Reduced motion:** the menu appears in place with no growth or travel;
  focus still moves into it on open and returns to the button on close.

### 8. Search That Opens Softly
- **Function:** the search field expands smoothly from its icon into a full
  input, inviting typing without a jarring page change, and collapses back
  when dismissed.
- **Reduced motion:** the field appears at full size immediately, already
  focused; closing returns focus to the search icon. No width animation.

### 9. Progress That Follows Along
- **Function:** a thin progress bar that fills as the visitor scrolls through
  a long page or article, answering "how far am I, and how much is left?"
  at a glance.
- **Reduced motion:** the bar may still fill — it reports position rather
  than decorating — but it updates directly with scroll, with no easing,
  lag, or catch-up animation of its own.

### 10. The Liquid Heart
- **Function:** a like/favourite heart that fills with a liquid rise and a
  small overshoot when tapped, turning a state change into a moment of
  feedback the visitor can feel.
- **Reduced motion:** the heart fills instantly, with no rise, bounce, or
  particles; the filled/unfilled state and its accessible label carry the
  meaning.

---

## Sources

This protocol was assembled from launch and design checklists shared on
Instagram Reels on 2026-12-18, credited here as requested by their authors'
handles:

- Launch checklist — @omestredosites (Instagram Reels, 2026-12-18)
- Micro-transitions — @jorgedaweb (Instagram Reels, 2026-12-18)
- Legal checklist — @o.lucasevangelista (Instagram Reels, 2026-12-18)
