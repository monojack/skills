# Acceptance and staged pilot

Use these checks for the relevant class of asset; do not force unrelated features, fixed budgets or an engine choice. The manifest is the contract for the particular asset. Report measured observations and whether the intended function is demonstrated, not a generic quality score.

## Example part plans

| Asset | Independent parts and interface | Demonstrate |
| --- | --- | --- |
| Hinged storage case | Shell and hollow lid; hinge axis through actual joining hardware; latch at matching surface | Open lid through intended arc without clipping shell; show interior and close to aligned latch. Separate rigid meshes, no unnecessary humanoid rig. |
| Armored character | Continuous skin around shoulders/elbows; torso garment bound to same skeleton; rigid shoulder plate where design permits; detachable backpack mount | Neutral, arm reach, overhead and walk; skin and garment bend, plate keeps shape and clears shoulder, pack remains attached. Swap pack mid-animation only when required. |
| Static architectural module | Independently reusable wall, frame and door; matching grid/interface dimensions | Assemble two neighboring modules and inspect seam, scale, material continuity; animate door only if interactive. |

A disconnected-island split in Blender can recover existing separate shells (Edit Mode > Separate > By Loose Parts); it cannot invent viable interfaces or separate connected semantic regions. A scene count does not replace a part manifest. Hidden surfaces and seams are best inspected in isolation and again under motion.

## DCC checks and evidence

For assets with reusable foundations, verify the approved physical scale, proportions, landmarks and mating interfaces on the actual untextured foundation before fitting dependents. For customizable characters, check the body without equipment, consistent head/body transition, neutral and representative poses, and the absence of permanent geometry or shading from removable garments. Compare measured dimensions against the approved specification; compatible parts must conform to that base. Follow [interchangeable component checks](wardrobe-system.md) and record actual tested combinations, gaps and unresolved limitations. A generic avatar, blockout or approved illustration is not evidence that the final asset fits.

For reference-driven multipart assets, retain [registered reference preparation and early gray fit](reference-registration.md) evidence before the material pass. Repeat fit checks on the final textured and rigged assembly; do not substitute a 2D collage or a successful tool result for actual mesh alignment.

- Save an editable scene and reload it without silently using stale texture paths. Retain high-detail sources and original files. Verify textures are packed or relative and actually accessible.
- Compare named intended objects, per-part dimensions/pivots/rest transform, original and final polygon counts (quads, triangles and triangle equivalents), material slots and UV sets; identify intentional changes. Look at wireframe around joints and interfaces. Check normals, undesirable open boundaries, fragments, silhouette and UV distortion. An intentional open surface is not an automatic failure.
- If transferring detail, align high and low geometry in the same frame and test selected-to-active bake or equivalent; inspect the map and its application under changing light. Check PBR map usage and actual resolution/channel layout. A texture generation result might be plausible yet unrelated to the original high-poly detail.
- When rigging is in scope, inspect skeleton hierarchy, rest pose, vertex groups/assigned weights on deformable regions, normalized weights where required, rigid attachments and extreme poses. Capture an animation or pose sequence; verify no disconnected motion, stretching at seams, visible sliding or unintended intersections. For rigid moving parts, measure actual pivot and clearance; no rig required unless the target needs one.
- Export selected asset and its dependencies, then import into a fresh DCC scene. Compare object hierarchy, counts, units, transforms, material assignments, skeleton and the actual evaluated pose or motion. Inspect the imported clip’s frame range and duration before comparing matching poses; an importer can shift frame indices. Reopen original scene independently. Keep notes on format-induced triangulation or changes rather than assuming a source polygon count equals runtime triangles.

## Engine checks (only if an engine target was requested)

Use the installed engine's documented importer and project-specific policies. For Unreal, check [FBX skeletal mesh pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine), [Interchange options](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-import-reference-in-unreal-engine), and [modular characters](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine). Import may combine skeletal meshes based on format and settings; inspect separate assets/components where swapping is a gameplay requirement. Check an independently measured dimension, root-bone scale, material assignment for small interior parts, and actual animation duration and equivalent sampled poses at elapsed times. Importers may resample animation: do not infer a universal frame offset or apply an arbitrary scale correction. Do not force any particular import pipeline, LOD, Nanite, platform or optimization policy.

Validate actual asset names and references, world scale, materials/UVs, skeleton compatibility, animation, collisions/pivots and representative rendered views. Invoke one representative action in the real game if runtime is part of the task. For runtime gear swaps on moving characters, demonstrate a change during movement and restoration of the previous or fallback state. For static modules, assemble and test adjacent pieces. Report source, imported and relevant rendered representations separately. Distinguish DCC-only checks, actual engine imports and packaged gameplay evidence.

## Live provider pilot

Use one small neutral or authorized reference, two meaningful adjacent parts, and a predetermined acceptance action. A hinged case with shell/lid and an armored shoulder with continuous body are different test classes; choose the one relevant to the intended asset. For a full multipart-character test, include a continuous deforming region plus one rigid or skinned accessory.

1. Prepare the part manifest, source references (one clear view plus reliable side/back views if available), scale/rest frame, and one measured action. Complete the applicable [reference and split reviews](approval-workflow.md) before constructing any new meshes, including a temporary blockout. No provider credit spend yet.
2. If testing the official guide, follow the guide recipe exactly for the selected parts, including its paired texture passes and Smart UV; any intentionally reduced pilot must be explicitly labelled an adaptation. If comparing another route, use matching operations and identical references. Estimate each operation, including HD detail, Smart UV, both texture passes, PBR, image services, export and any rigging. Keep the part references distinct and obtain approval for a bounded job scope before submissions.
3. Start with one representative pair. Verify the base before its dependent part. Save raw outputs and task evidence. Check fit with the referenced landmarks before approving further paid operations. For a guide pilot, retopologize, apply Smart UV, verify the untextured parts in the registered assembly, resolve any fit/UV problems, obtain the applicable assembly decision unless waived, then complete the two-pass/PBR workflow before the final material assembly; verify actual UV correspondence and material refinement. For other workflows, follow the selected route. Inspect individual outputs, optional bake and materials in the assembled frame. If one piece is unusable, retain the evidence and stop or repair it instead of blindly rerunning.
4. Export, assemble, rig or assign rigid pivots in Blender, then save and reimport to a fresh scene. Run the particular acceptance poses/actions and capture evidence. When an engine project is available, import and repeat the action in the engine.
5. Record what worked, stage-specific cost, repair time and source/returned/exported part structure. If a vendor UI-only operation, plan limit, missing engine, or unavailable source prevents a check, mark it blocked or unverified. A valid skill file, schema review, or synthetic DCC roundtrip is not a live provider end-to-end pass.

For testing alternatives, compare a direct low-poly model against another direct low-poly model on the same reference, or two retopology operations on the same high-poly part; do not infer a better multipart pipeline from a single-image aesthetic leaderboard.


## Optional local interoperability smoke test

If useful to check the DCC environment before a paid pilot, run the bundled synthetic fixture in a new background process with a **new** scratch output directory:

```sh
blender -b --python-exit-code 1 -P <skill-dir>/scripts/blender_smoke_test.py -- --output-dir <new-scratch-directory>
```

It creates and checks a small high-to-low normal bake, separate quad sleeve and rigid plate, shared two-bone skinning, animated FBX export/reimport, normalized weights, UVs and measured motion. Inspect the resulting JSON, Blender files and log. It does not import provider assets or test actual game art, a full character, or Unreal. This is an optional troubleshooting aid, not a gate every project must run.
