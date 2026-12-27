> Generated mirror. The canonical file is `agent-pack/.agents/skills/image-edition/SKILL.md`.
> This copy exists because static hosts often skip dot-directories.
> Do not edit here: run `python3 scripts/sync_skill_mirror.py`.

---
name: image-edition
description: "Edit, retouch, compose and generate raster images with identity and quality preserved: pose/expression variants of a character, photo framing and screenshot-UI removal, cutouts of real objects, thumbnails, covers, avatars and image sets. Use when creating or changing an image — editar imagem, gerar imagem, trocar pose, enquadrar foto, recortar, thumbnail, capa. Do not use for video editing, interface design with no image deliverable, or pure format conversion with no visual judgement — não use para vídeo nem só converter formato."
license: CC-BY-4.0
metadata:
  author: ATLAS
  version: "0.1.0"
compatibility: Requires an image viewing tool and either a generative image-edit tool or a local raster editor (Pillow/ImageMagick class); neither may be assumed — inventory first.
---

# Image Edition

Original ATLAS synthesis. It fuses credited open skills (see Sources &
credits) with field lessons from real deliveries; it is not a bundled copy
of any third-party skill. The companion formation file
`professions/media-video-3d.md` (Image section) covers delivery formats,
thumbnail rules and licensing records — load it alongside this skill for
delivery work, do not duplicate it here.

## The contract

An image task is done when the **final file was actually looked at** and
matches the brief: same identity, same style, intended change only.
A prompt sent, a tool exit code, or a file size is not proof. Never
declare an image ready without viewing it; if you cannot view it, say
so plainly and name what remains unchecked.

## Workflow

1. **Inventory.** Confirm what exists: image viewing, generative edit,
   local raster tools, output formats supported. Unknown capability
   counts as absent. A missing tool is a stated limit, not a silent
   downgrade (no SVG/CSS mockup passed off as the requested raster).
2. **Probe before editing.** Open and look at every source image.
   Record real dimensions, format, alpha, EXIF/GPS presence. Decide
   what each input *is*: edit target, identity reference, style
   reference, or raw material to cut from. Confusing these roles is
   the most common cause of identity drift.
3. **Write the brief as change + invariants.** Every edit instruction
   names what changes AND what must stay fixed: identity/face,
   proportions and height, pose, framing, palette, style, text.
   "Make it prettier" is not a brief. The user's choices (size, crop,
   color, strength) are theirs; do not invent defaults that change
   the result — ask one concise question only when it materially does.
4. **Pick the smallest sufficient route.**
   - *Deterministic pixels* (crop, resize, frame, strip UI/metadata,
     format, watermark, batch): local raster tool. Pixel-exact,
     repeatable, no identity risk. Never regenerate what a crop solves.
   - *Generative edit* (pose, expression, background, retouch,
     inpaint): image model, fewest passes possible — every extra
     pass drifts identity. Combine compatible changes into one
     identity-locked pass; isolate structural changes.
   - *Real object, real quality:* when a real thing must look real
     (a specific vehicle, product, place), cut it out of a real
     photo instead of asking a model to redraw it. Generated
     stand-ins read as fake exactly where the user cares most.
   - *Generation from scratch:* only when no source must be preserved.
5. **Non-destructive always.** Originals are never overwritten; output
   is a new file, versioned (`name-v1.png`, `name-v2.png`). Refuse an
   output path that resolves to the input. Keep the source, prompt
   and settings so the result is reproducible.
6. **Verify by looking.** Open the final image. Check at 100%: hands
   and fingers, text spelling, edges and cutout seams, eyes/teeth/
   ears/hairline on people, repeated patterns, watermarks or UI
   leftovers. Then check at delivery size: readable, focal subject
   clear, nothing clipped. For sets, build a contact sheet and
   compare side by side before announcing (see Sets).
7. **Correct surgically.** One targeted correction pass for the named
   defect, repeating all invariants in the prompt. Translate vague
   feedback into one changed dimension ("brighter" = lift exposure,
   not whiten globally; "cleaner" = blemishes, keep pores and shape).
   If a correction makes identity worse, revert to the previous
   version instead of stacking passes.
8. **Deliver with records.** Final path, dimensions, format, what
   changed, what was preserved, prompt/source/license record, and
   honest limits. Label AI-generated media where platform or policy
   requires. Never send/post an image to anyone without the user's
   approval of the exact file, caption and recipient.

## Identity and character work

Identity fidelity outranks beautification and outranks the requested
change when they conflict — surface the conflict instead of silently
trading the face away.

- Lock by default: face geometry and recognizable details, apparent
  age, skin-tone family, body proportions and height, art style,
  line work, palette, framing. Unlock only what the user named.
- **Pose/expression libraries: one pose at a time.** Edit the original
  reference at its original height and framing, changing only the
  gesture/expression. Asking for a whole A–Z sheet in one generation
  shrinks the character, lowers the framing and genericizes the face
  — the sheet looks complete and every cell is wrong. Build the set
  cell by cell from the same originals, then assemble the sheet.
- Keep the same base across a set: same character, same style, same
  scale and ground line; only the named item changes. A set where
  each image quietly re-invents the subject is a failed set even if
  each image is pretty alone.
- Portraits: restrained retouch, believable skin texture and
  asymmetry preserved; "more professional" must not become a
  different, AI-perfect person. Reconstruct only the hidden region
  (hat removal, background repair), nothing else.

## Photos, screenshots and framing

- Frame to the final aspect first (portrait 4:5, wide 16:10, square,
  platform size), then crop inside it — cropping first and framing
  later loses the subject.
- Screenshot sources: remove *all* app/phone UI (status bar, buttons,
  watermarks, map chrome) by cropping to the photo region; verify no
  UI fragment survives at the edges at 100%. If UI overlaps the
  subject, say so instead of painting over people.
- Strip EXIF/GPS before any external delivery unless the user wants
  it kept; bake orientation into pixels first. Unknown metadata
  state is not "clean" — check, or state unchecked.
- Cutouts: clean alpha edges, no halo/fringe against both light and
  dark backgrounds; keep the original photo as provenance.

## Sets and batches

- One recipe for the whole set: same base, style, framing, naming.
  Batch deterministic operations in one pipeline pass with a fixed
  operation order; report per-file success/failure, never a blanket
  "done" over partial failures.
- **Contact-sheet gate:** assemble all items side by side at equal
  scale and inspect before announcing. Drift in height, style, face
  or palette is invisible one-by-one and obvious in the sheet.
- Refuse rather than degrade: out-of-scope requests (vector work,
  RAW, animation frames, generative fill with only a raster tool)
  get a plain refusal and the nearest honest alternative.

## Prompt craft for generative edits

- Label each input's role in the prompt ("Image 1: edit target and
  identity reference; Image 2: style reference only").
- Structure: intended use → exact changes → invariants → realism/style
  requirements → short avoid list. Specific beats adjectives.
- Read back the saved file's real dimensions/format; models rescale
  internally — never assume requested size equals delivered size.
- Keep prompt, model/tool, source files and license in the delivery
  record. An image nobody can reproduce or attribute is a liability.

## Done gate

- Final image viewed by the agent (or viewing explicitly declared
  impossible), at 100% and at delivery size.
- Identity/style/framing match the source where preservation was
  required; only the named change differs.
- Sets passed the contact-sheet comparison; batches report per file.
- Original untouched; final path, dimensions and format reported
  from the file itself, not from the request.
- Prompt/source/license recorded; AI labeling applied where required.
- Nothing sent, posted or published without exact-file approval.

## Sources & credits

Original synthesis in ATLAS's own words; no source text reproduced.
Methods were adapted from the credited open skills below — verify
license at the pinned source before redistributing any of *their*
material; this file itself is CC BY 4.0 (ATLAS).

| Source | URL | License | What was adapted |
|---|---|---|---|
| kajisho5/imagemagick-skill | https://github.com/kajisho5/imagemagick-skill/tree/ab7e59bb3ac49f8b0b31a2dbd60d9e18128021c8 | MIT | Probe → edit to new file → check → look; never overwrite originals; refuse instead of silently degrading; unknown metadata is not clean |
| konrad image-editing skill (jlbauss/konrad) | https://github.com/jlbauss/konrad/blob/4f687dc65bd204377bda8b950aefd69eba20bfef/image/opencode/skills/image-editing/SKILL.md | MIT (per file frontmatter) | Fixed pipeline order, batch per-file reporting, quality/format guide, verify-before-reporting with honest verdicts |
| lovstudio professional-portrait | https://github.com/lovstudio/skills/blob/1ecae2759307bd9093ae5f7e724a69b30be2ca5c/skills/professional-portrait/SKILL.md | MIT (per file frontmatter) | Identity fidelity over beautification, invariant locking, fewest generative passes, one-dimension feedback translation |
| ATLAS media-video-3d profession | `professions/media-video-3d.md` | CC BY 4.0 (ATLAS original) | Delivery formats, thumbnail rules, hands/text/edges at 100%, prompt/source/license record |
| Lucas Gabriel field lessons | ATLAS owner deliveries, Dec 2026 | CC BY 4.0 (ATLAS original) | Pose-by-pose at original height, real-photo cutout over redraw, screenshot-UI removal framing, contact-sheet gate for sets |
