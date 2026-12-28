> Generated mirror. The canonical file is `agent-pack/.agents/skills/web-3d/SKILL.md`.
> This copy exists because static hosts often skip dot-directories.
> Do not edit here: run `python3 scripts/sync_skill_mirror.py`.

---
name: web-3d
description: "Build polished interactive 3D for the web with three.js or react-three-fiber/drei: procedural models, glTF loading/inspection/optimization, PBR materials, lighting/shadows, shaders/particles, animation, mobile performance budgets, accessibility and visual proof. Use for 3D sites, product viewers, simulators and model work in the browser — site 3D, modelo 3D, three.js, WebGL, glTF, shader. Do not use for Blender authoring (see blender-3d) or 2D canvas games."
license: CC-BY-4.0
metadata:
  author: ATLAS
  version: "0.1.0"
compatibility: Requires a browser with WebGL2 for proof; three.js version must be declared and pinned (methods verified against r186-r188 era APIs, Dec 2026). Never assume GPU performance — measure on a representative device.
---

# Web 3D

Original ATLAS synthesis fusing credited open skills (see Sources &
credits). Companion: `blender-3d` for authoring/export, and
`professions/media-video-3d.md` for delivery standards.

## The contract

A 3D scene is done when it was **rendered and looked at** on phone
and desktop proportions, runs within a declared performance budget,
and every model part the code addresses by name still exists after
optimization. Code that compiles is not proof; a screenshot at one
size is not proof.

## Router — decide first

1. Vanilla three.js or react-three-fiber? R3F only inside a React app;
   vanilla for static/embeddable pages. Never mix render loops.
2. Model ready (glTF) or procedural (code-built)? Procedural when the
   object must react to parameters (simulators, configurators);
   glTF when authored detail matters.
3. Shader on real geometry (ShaderMaterial/chunks/TSL) or fullscreen
   creative shader (fragment/GLSL cookbook)? Different toolboxes.
4. Mobile first? Budget DPR, shadow map, texture size and draw calls
   before adding effects; measure, then decorate.

## Models: inspect → fix → optimize

- **Inspect before loading blind:** node names as three.js sees them,
  animation clips, bones, bounds, file bytes, estimated GPU memory,
  required decoders (Draco/meshopt/KTX2). Render a 6-angle contact
  sheet of the raw model before integrating.
- **Fix the classic breakages:** black (normals/material), invisible
  (scale/frustum), enormous or off-center (units/origin), inside-out
  (winding), loader errors (decoder path/version).
- **Optimize with a preset and a report:** gltf-transform presets
  (web/hero/configurator/animated/mobile/lossless). Golden rule:
  never optimize without listing the part names the code uses —
  default join/palette/flatten renames or merges parts and silently
  breaks name-based code. Before/after report mandatory: bytes,
  triangles, draw calls, names removed.
- Assets from libraries keep their own license and CREDITS file;
  skill license never covers third-party models.

## Scene craft

- PBR materials, HDR environment, one shadow-casting light by
  default; shadow map sized to the budget, not the ego.
- Geometry: merge static, instance repeated, BatchedMesh where fit;
  dispose geometries/materials/textures on teardown — GPU leaks are
  invisible until the tab dies.
- Animation: mixer/clips for authored motion, code easing for UI
  motion; in R3F never setState inside useFrame.
- Particles/shaders: GPU Points, curl/flow noise; mobile ceilings —
  fbm ≤5-6 octaves, mediump precision care, DPR cap (≤1.5-2).
- Interaction: raycasting with named parts, keyboard alternative,
  reduced-motion respect, non-3D fallback content for accessibility.

## Performance gate

Declare budget before building (target device, DPR cap, max draw
calls, texture ceiling, model bytes). Measure frame time on a
representative phone proportion; shader compile stalls and fill rate
are the usual killers. Demand frameloop in R3F when the scene is
mostly static. Report measured numbers, not vibes.

## Done gate

- Rendered and viewed at phone (390px class) and desktop sizes;
  nothing clipped, controls reachable, text legible over the scene.
- Model contact sheet + before/after optimization report when a
  glTF was touched; named parts verified present.
- Performance budget declared and measured; limits stated honestly
  (untested devices named).
- Language selector (when the app has one) never over the logo;
  choice saved.
- Nothing published/deployed without the owner's approval.

## Sources & credits

Original synthesis in ATLAS's own words; no source text reproduced.
Verify license at the pinned source before redistributing any of
*their* material; this file itself is CC BY 4.0 (ATLAS).

| Source | URL | License | What was adapted |
|---|---|---|---|
| CloudAI-X/threejs-skills | https://github.com/cloudai-x/threejs-skills/tree/9dd1234d3a3bbc23be6d0d46bce63c2962b940c6 | MIT | API-current three.js/R3F method, geometry/materials/lighting/loaders/shaders/performance, common-mistakes discipline |
| emiliodominguez/threejs-skills | https://github.com/emiliodominguez/threejs-skills/tree/03856a2a49c3b5ad33045117941e9681ce8800e8 | MIT | Model inspect/fix/optimize layer, contact sheet, name-preservation rule, before/after report |
| iart-ai/webgl-animation-skills | https://github.com/iart-ai/webgl-animation-skills/tree/e4430a8537dbc7427941ba717a6af4b5e9ca8d32 | MIT | Creative GLSL, particle systems, seek/freeze screenshot proof harness idea |
| cesartevisual/threejs-skills | https://github.com/cesartevisual/threejs-skills/tree/5cfa51613fe0182dcca3a9369eb87ea51c4918a0 | MIT | Accessibility, visual QA testing, mobile performance budgets, product-viewer patterns |
