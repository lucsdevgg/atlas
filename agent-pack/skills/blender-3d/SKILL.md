> Generated mirror. The canonical file is `agent-pack/.agents/skills/blender-3d/SKILL.md`.
> This copy exists because static hosts often skip dot-directories.
> Do not edit here: run `python3 scripts/sync_skill_mirror.py`.

---
name: blender-3d
description: "Author 3D models in Blender by script: procedural modeling (Geometry Nodes/modifiers), hard-surface, retopology/UV, PBR/baking, game optimization with budgets, and verified glTF/FBX/USD export with reimport QA. Use for creating or fixing 3D models, assets and scenes in Blender — modelo 3D, Blender, modelagem procedural, exportar glTF. Do not use for browser rendering (see web-3d)."
license: CC-BY-4.0
metadata:
  author: ATLAS
  version: "0.1.0"
compatibility: Requires Blender installed (methods target 4.x-5.x; declare exact version). Headless bpy is the default path; live MCP/bridge executes generated Python without sandbox — only with owner approval in a disposable environment.
---

# Blender 3D

Original ATLAS synthesis fusing credited open skills (see Sources &
credits). Companion: `web-3d` receives the exported model.

## The contract

A model is done when it was **exported, reimported and looked at**:
mesh, skin/motion and materials survive the round trip, budgets are
measured, and a multi-angle preview was viewed. A .blend that only
looks right in the authoring viewport is not proof.

## Paths

- **Headless first:** `blender --background --python script.py`.
  Deterministic, reviewable, no live session to corrupt. bpy scene
  setup/cleanup, objects/transforms, raw mesh data, bmesh,
  modifiers, Principled materials, import/export operators (note
  4.x vs 5.x operator renames, e.g. wm.obj_*).
- **Live MCP/bridge:** only with explicit owner approval, disposable
  scene, and the understanding that generated Python runs unsandboxed.
- Never embed API keys for generation services (Tripo/Meshy/etc.);
  cost and key use are confirmed before any call.

## Procedural modeling

Parameters → variations → realize/bake → optimize → export.
Geometry Nodes or modifier stacks for rocks, modular buildings,
vegetation, roads, pipes, cables, panels. Test parameter extremes,
not just defaults — procedural systems break at the edges. Bake/
realize before export; the receiving engine gets geometry, not your
node graph.

## Craft checklist

- Hard-surface: bevels catch light; no razor edges on hero assets.
- Retopology/UV: quad flow where deformation happens, UV islands
  with margin, texel density declared.
- PBR/baking: bake maps at declared resolution, check seams in the
  preview, not in the node editor.
- Game/web optimization: triangle and texture budgets per asset
  class, LODs compared visually, not just counted.
- Asset QA: topology, UVs, weights, missing textures, scale/origin,
  multi-angle preview renders viewed before delivery.

## Export gate (the seam that matters)

Export GLB (web) / FBX / USD → **reimport into a clean scene** →
verify mesh count, skin, animation frames, materials, scale and
part names → preview renders. Then hand to `web-3d` inspect/
optimize with the name list the code will use. This Blender → glTF →
three.js seam, verified on both sides, is the deliverable.

## Done gate

- Export reimported and verified; preview viewed from several angles.
- Budgets measured (triangles, texture bytes, file bytes).
- Blender version and script recorded; scene reproducible from script.
- Licenses/CREDITS for any third-party asset kept with the model.
- Nothing published without the owner's approval.

## Sources & credits

Original synthesis in ATLAS's own words; no source text reproduced.
Verify license at the pinned source before redistributing any of
*their* material; this file itself is CC BY 4.0 (ATLAS).

| Source | URL | License | What was adapted |
|---|---|---|---|
| EL4CTEO/blender-skills | https://github.com/EL4CTEO/blender-skills/tree/d26a1324ab74b5e1b952b1f7d5e776231d3aae8e | MIT | Geometry Nodes, hard-surface, retopology/UV, PBR/baking, game optimization, export pipelines with reimport QA, asset QA |
| TerminalSkills/skills blender-scripting | https://github.com/TerminalSkills/skills/tree/7e76370418c652bea0e656b351cdc1644b446fee | Apache-2.0 | Headless bpy without MCP, bmesh/modifiers/materials, import/export, procedural examples |
| arjun988/blender-skills procedural-modeling | https://github.com/arjun988/blender-skills/tree/7738b6a02d974a4c6c40ae071ac9e5976b104f26 | MIT | Procedural parameters→variations→realize/bake→optimize→export, parameter-extreme testing |
