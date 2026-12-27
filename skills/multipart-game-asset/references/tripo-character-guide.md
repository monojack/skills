# Tripo reference-first character recipe

Source: Tripo's [High Quality Game Character Workflow with Tripo H3.5 and GPT 6.3 Astra](https://www.tripo3d.ai/tutorials/game-character-workflow-tripo-h3-5-gpt-6-3-astra), published December 15, 2026, reviewed December 27, 2026. This is a faithful operational adaptation of its seven production stages and troubleshooting advice, with additional game-asset acceptance checks. Read the original guide and current [Studio MCP adapter](tripo-studio.md) when running the recipe; API aliases and plan entitlement can change. The guide's example is a stylized elf, not a universal character design or a proof that any AI output is ready to ship.

**Execution contract.** Follow the sequence below when reproducing the tutorial. Record one row per part (identity, role, reference views, geometry and texture settings, resulting model/export IDs/files, retention of UVs and transforms, validation). Obtain approval for the projected charges and input sharing first. A blocked or missing operation is an explicit deviation, not an instruction to switch providers, downgrade features or skip a step. Keep unapproved follow-on work out of scope.

## 1. Prepare separate reference images

Begin with an agreed full-character reference/rest pose and a consistent view of its overall proportions. In Studio's 3D Workspace, select Generate Image and the **Character Extraction** template; inspect the resulting separated design elements. Use the cutout feature to save one individual picture for each element. Further isolate elements that require individual control, particularly hair versus head for the tutorial's character, and the clothing/accessories relevant to the specific design. Use editing and image upscaling if the extraction needs it. Keep the original overall reference as the assembly target. Do not generate the whole character and attempt to repair one fused mesh afterward.

For a complex garment or concealed surface, obtain consistent auxiliary references and label which details are inferred. Record how pieces align, which parts share a deforming body/skeleton, and which must be movable or detachable; preserve connected skin at bending joints. The guide's independent surface budgets do not mean every limb needs a separate rigid mesh.

**MCP boundary:** the current Studio MCP has no documented Character Extraction template selector or named-component cutout control. `tripo_split_image` is background removal only. Use Studio's actual UI for this step, or explicitly agree on a local/approved image-preparation equivalent. A grid containing all components is not an individual reference. Do not call `tripo_segment_model` as a substitute for this pre-generation image step.

## 2. Generate each extracted part, independently

Use the H3.5 HD model for the detailed parts and keep initial texture generation disabled. The tutorial uses the standard geometry setting for the smooth stylized head and the higher-detail setting for fabrics or detailed accessories. Match that choice to the actual subject; a stylized face should not acquire unwanted microgeometry. The Model panel accepts image inputs (the guide lists JPG/PNG/WEBP up to 20 MB); confirm current limits.

Hair is the guide's specific exception: use Smart Mesh directly where its silhouette matters more than fine surface geometry. Choose the supported current P2 Smart Mesh option where applicable; the guide names the model family for hair, not a mandatory hair-only version. Otherwise follow the H3.5 route. For parts whose far side matters, use consistent multiview inputs. If additional views are unavailable, the guide recommends its multiview image generation feature; inspect and correct synthesized views before using them.

Current MCP mapping (verify live schemas): HD generation via `tripo_image_to_model` or `tripo_multiview_to_model`, family `hd`, version `v3.5-20261108`, `texture=false`, triangle-only; quality `standard`/ `detailed` corresponds to the guide's Ultra Mesh Quality switch. Direct Smart Mesh P2 example: family `smart_mesh`, version `Nexus-v2.0-20260801`, `quad=true`, `texture=false`. Do not enable the separate Generate in Parts option for an already isolated part. For generated views, download and re-upload each correct view using the adapter contract. Save each original mesh and completion evidence; reject individually fused/unusable parts before advancing.

## 3. Retopologize and unwrap every applicable part

On each eligible H3.5/high-resolution part, choose Retopo, quad topology, P2.0 Smart Mesh, and **Smart UV enabled**. Set a project-appropriate target that protects silhouettes and deformation while avoiding unnecessary geometry. Inspect the result's wireframe and UVs on each part. Export or retain the high-resolution original separately for possible later detail transfer. Do not apply a single retopology operation to the fused assembly.

For the current Studio MCP use `tripo_smart_low_poly_model` with that individual source model ID, `model_version="P-v4.0-20261209"` (P2 retopology, not the direct generation version), `quad=true`, `smart_uv=true`, an appropriate `face_limit` and the schema-required `do_bake` setting. The guide starts with untextured geometry and does not specify a bake command; use `do_bake=false` for faithful untextured retopo. A separately requested high/low bake is additional work, not the generated normal map.

Direct P-series hair is already game-resolution and the retopo documentation explicitly excludes it from this high-poly operation. Inspect its topology and UVs; if necessary, use a supported UV operation instead of resubmitting it to retopo. This is the documented compatibility resolution, not a claim that the tutorial shows a hair-specific UV tool call. Smart UV consumes additional credits and has a higher plan requirement; establish entitlement before starting. If unavailable, stop or obtain approval for a clearly labelled local UV adaptation, rather than silently dropping the step.

## 4. Generate both textures and PBR on each final part

After retopology and the final initial UV layout, process each part as follows:

1. Generate a base color with the **Remove Lighting** toggle enabled. Retain the output as the neutral material basis.
2. Generate a second version with Remove Lighting disabled. Preserve it separately as a source of additional stylized detail, not as the material to ship on its own.
3. Produce the PBR set (at minimum base color, roughness, metallic and normal). Inspect the delivered files, not just a thumbnail. Retain the two base-color passes and the maps for later refinement.

For the MCP use two separate `tripo_texture_model` operations with `delight=true` and `delight=false` respectively. Use the same approved part and compatible UV layout, same intended appearance/reference and texture resolution; each task needs its own stable idempotency key and output model/receipt. Do not overwrite or lose the first pass when creating the second. Use `tripo_generate_pbr` after both passes; the guide does not specify the underlying task ID, so use the delivered clean-texture model where the current tool supports it. Verify the actual UV correspondence and preserve the matching PBR maps. If the outputs differ in topology or UVs, map/project them onto the agreed final part and verify alignment before compositing. Do not pretend separate generated passes necessarily share a UV layout.

Repeat stages 2–4 for all reference parts before final assembly. A single texture pass or base-color-only output is a reduced workflow, not an exact reproduction of the tutorial. Asset suitability/plan entitlements and the intended texture resolution determine charges; no automatic retries.

## 5. Assemble the character in Blender (or the selected DCC)

Export the model parts and both texture passes/PBR maps, or use the official DCC bridge if available. Prefer an exchange format that preserves editable topology and materials; inspect the imported objects. Bring them together in one editable scene, use the full reference to restore component scale, placement and overall silhouette. Keep the intended objects separate. Review each part's mesh and UV layout; fix flaws, offsets, hidden interfaces and inconsistent symmetry. Ensure intentionally symmetric areas, particularly the head in the guide's stylized example, are symmetric; do not eliminate deliberate asymmetry. If any geometry or UV correction invalidates a pass, transfer or regenerate only the affected maps with approval. Preserve both input and corrected scene. Do not use a destructive join to hide fit problems.

## 6. Refine the generated materials

In Substance 3D Painter, as used in the tutorial, or a user-authorized equivalent compositing/painting workflow, layer the second (lighting-included) pass above the neutral one. Use selective blending/masking to retain wanted surface information and stylistic detail while avoiding environmental illumination as permanent material color. Inspect the result against the reference and in multiple lighting conditions. Refine the associated metallic, roughness and normal maps to be coherent with the revised base color; fix seams, artifacts and color-space/channel conventions. Keep source layers editable or reproducible and export the final matched texture maps. Generated materials are inputs to this refinement step; do not mark the asset complete at initial texture generation.

Equivalent tooling is acceptable because the guide permits it, but silently omitting this compositing/refinement step is not. Do not purchase or install a subscription application just to follow the example.

## 7. Agent scene and game-engine handoff, if requested

The tutorial provides the assembled model and its textures together, uses GPT-6.3 Astra with Blender MCP to compose an intro and correct animation/background/framing, and adds Tripo Studio MCP plus its official skill to source the supporting scene assets rather than procedurally making placeholder geometry. **In a faithful reproduction of that complete scene stage, use Tripo for the approved generated scene asset list, and let the agent focus on staging, lighting, composition, integration, and animation.** Do not silently substitute procedural primitives for those assets. This constraint applies to the tutorial scene route, not unrelated games, functional cleanup geometry, or the user's general Blender workflow. Blender MCP is the example's control method, not a claim that headless Python cannot execute the same DCC work; use the supported client the user has, and identify any actual deviation from the example. Do not switch LLMs, providers or install tools without authorization.

If a playable/animated character is requested, create or reuse one compatible shared skeleton and choose an appropriate rigging method. The guide shows animation adjustments but does not publish a specific rig, bone hierarchy or skin-weight algorithm. Validate the real deformation, rigid attachments and intended motions as an added production check; do not claim auto-rig alone proves them. Avoid creating five unrelated skeletons for five clothing elements.

Render and review the assembled model against the reference. For a requested intro, review actual scene framing, lighting, background and animation in successive passes. Package the editable Blender file, dependencies/textures, exchange files and animations as appropriate for the specified engine. In Unreal, import the actual delivered files and verify scale, skeleton/materials, scene placement and representative motion. A packed .blend alone is not proof of direct compatibility. Do not claim a successful engine import if no editor is available. If the user only requested the asset, deliver the finished model and relevant verification without creating an unsolicited intro or buying more assets.

## 8. Troubleshoot without silently changing the recipe

- Detail is absent: reassess whether a finer reference split is necessary; use increased geometry or texture resolution/Ultra on suitable parts only when justified, permitted and available. Do not make 8K a universal requirement.
- Stylized face looks overworked: use the standard HD quality setting rather than adding fine geometry.
- Poor unseen side: use reliable additional angular references/multiview rather than pretending the single image constrained it.
- Baked shading is visible in game: preserve neutral base color and use the second pass only as a controlled detail layer.
- HD triangles are expected; for quad editing use the P2 retopology step with a quad-preserving format. If the mesh is too expensive for the actual game target, revise its density based on the rendering and motion evidence.
- Export or Smart UV denied: verify the actual subscription/allowance and stop or request an explicit adaptation. MCP does not inherit Studio free trials or promotions.
- Scene contains placeholder blocks: in the full tutorial scene route, source the authorized supporting assets through Tripo instead; re-evaluate the actual rendered scene against the brief.

## Completion evidence

For every part, report the independent reference, generated/retopo result and UV evidence, both exported texture passes, PBR map set, corrected DCC object and refined final material. Where applicable, add the assembled rig/pose evidence and actual engine import. Keep a stage ledger: **done with evidence**, **blocked**, **user-approved deviation**, or **not requested**. Read the [validation reference](validation.md) and [Studio adapter](tripo-studio.md) for precise file/task handling. A documentation/schema review or synthetic Blender test is not a live end-to-end pass of Tripo or Unreal.
