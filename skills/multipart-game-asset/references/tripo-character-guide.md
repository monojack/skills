# Tripo reference-first character recipe

Source: Tripo's [High Quality Game Character Workflow with Tripo H3.5 and GPT 6.3 Astra](https://www.tripo3d.ai/tutorials/game-character-workflow-tripo-h3-5-gpt-6-3-astra), published December 15, 2026, reviewed December 27, 2026. This adapts the guide's asset-production stages and troubleshooting, with two additional production checks: registered component reference preparation and early untextured assembly validation. Cinematic/scene production in the vendor guide is outside this skill's scope. Read the original guide and current [Studio MCP adapter](tripo-studio.md) when running the recipe; API aliases and plan entitlement can change. The guide's example is a stylized elf, not a universal character design or a proof that any AI output is ready to ship.

**Execution contract.** Follow the sequence below when reproducing the tutorial. Record one row per part (identity, role, reference views, geometry and texture settings, resulting model/export IDs/files, retention of UVs and transforms, validation). Obtain approval for the projected charges and input sharing first. A blocked or missing operation is an explicit deviation, not an instruction to switch providers, downgrade features or skip a step. Keep unapproved follow-on work out of scope.

## 1. Prepare separate reference images

Begin with an agreed full-character reference/rest pose and a consistent view of its overall proportions. Follow [registered reference preparation](reference-registration.md) stages A–C: coherent orthographic views when needed, preserved masks/crop transforms, consistent scale/landmarks/attachment interfaces, constrained reconstruction of hidden surfaces, and a reviewed reassembly/contact sheet before approving generation. In Studio's 3D Workspace, select Generate Image and the **Character Extraction** template; inspect the resulting separated design elements. Use the cutout feature to save one individual picture for each element. Further isolate elements that require individual control, particularly hair versus head for the tutorial's character, and the clothing/accessories relevant to the specific design. Use editing and image upscaling if the extraction needs it. Keep the original overall reference as the assembly target. Do not generate the whole character and attempt to repair one fused mesh afterward.

For a complex garment or concealed surface, obtain consistent auxiliary references and label which details are inferred. Record how pieces align, which parts share a deforming body/skeleton, and which must be movable or detachable; preserve connected skin at bending joints. The guide's independent surface budgets do not mean every limb needs a separate rigid mesh.

**MCP boundary:** the current Studio MCP has no documented Character Extraction template selector or named-component cutout control. `tripo_split_image` is background removal only. Use Studio's actual UI for this step, or an available approved image-preparation equivalent (for example Codex imagegen or a compatible Claude tool); document which route actually ran. The same registration checks apply to both. A grid containing all components is not an individual reference. Do not call `tripo_segment_model` as a substitute for this pre-generation image step.

## 2. Generate each extracted part, independently

Use the H3.5 HD model for the detailed parts and keep initial texture generation disabled. The tutorial uses the standard geometry setting for the smooth stylized head and the higher-detail setting for fabrics or detailed accessories. Match that choice to the actual subject; a stylized face should not acquire unwanted microgeometry. The Model panel accepts image inputs (the guide lists JPG/PNG/WEBP up to 20 MB); confirm current limits.

Hair is the guide's specific exception: use Smart Mesh directly where its silhouette matters more than fine surface geometry. Choose the supported current P2 Smart Mesh option where applicable; the guide names the model family for hair, not a mandatory hair-only version. Otherwise follow the H3.5 route. Choose single-view or multiview per part using the [sensible view defaults](reference-registration.md#sensible-view-defaults-by-component). Prefer multiview for prominent heads, hair, armor and complex clothing; use single-view for simple stylized heads or small straightforward accessories where it is sufficient. For parts whose far side matters, use consistent multiview inputs. If additional views are unavailable, the guide recommends its multiview image generation feature; inspect and correct synthesized views before using them.

Current MCP mapping (verify live schemas): HD generation via `tripo_image_to_model` or `tripo_multiview_to_model`, family `hd`, version `v3.5-20261108`, `texture=false`, triangle-only; quality `standard`/ `detailed` corresponds to the guide's Ultra Mesh Quality switch. Direct Smart Mesh P2 example: family `smart_mesh`, version `Nexus-v2.0-20260801`, `quad=true`, `texture=false`. Do not enable the separate Generate in Parts option for an already isolated part. For generated views, download and re-upload each correct view using the adapter contract. Save each original mesh and completion evidence; reject individually fused/unusable parts before advancing. Check the first high-risk pair against the shared assembly frame before committing to the remaining generation work where feasible; see the early fit checkpoint below.

## 3. Retopologize and unwrap every applicable part

On each eligible H3.5/high-resolution part, choose Retopo, quad topology, P2.0 Smart Mesh, and **Smart UV enabled**. Set a project-appropriate target that protects silhouettes and deformation while avoiding unnecessary geometry. Inspect the result's wireframe and UVs on each part. Export or retain the high-resolution original separately for possible later detail transfer. Do not apply a single retopology operation to the fused assembly.

For the current Studio MCP use `tripo_smart_low_poly_model` with that individual source model ID, `model_version="P-v4.0-20261209"` (P2 retopology, not the direct generation version), `quad=true`, `smart_uv=true`, an appropriate `face_limit` and the schema-required `do_bake` setting. The guide starts with untextured geometry and does not specify a bake command; use `do_bake=false` for faithful untextured retopo. A separately requested high/low bake is additional work, not the generated normal map.

Direct P-series hair is already game-resolution and the retopo documentation explicitly excludes it from this high-poly operation. Inspect its topology and UVs; if necessary, use a supported UV operation instead of resubmitting it to retopo. This is the documented compatibility resolution, not a claim that the tutorial shows a hair-specific UV tool call. Smart UV consumes additional credits and has a higher plan requirement; establish entitlement before starting. If unavailable, stop or obtain approval for a clearly labelled local UV adaptation, rather than silently dropping the step.

## 3a. Check the untextured assembly in Blender

Follow [the early 3D fit checkpoint](reference-registration.md#d-early-3d-fit-checkpoint-before-material-charges). Import the actual untextured generated/retopologized parts, register them in a shared scale and rest frame, inspect their alignment, fit and interfaces against the complete reference, and save a gray assembled scene and evidence. Resolve geometry/UV issues before texture submission. This is an intentional early validation addition to the guide, not a replacement for the final DCC assembly/refinement stage. Preserve high-detail originals; if the geometry had to be corrected locally, use the actual corrected model and verified UVs for the subsequent provider texture stages. Do not pay for both texture passes on unapproved incompatible geometry.

## 4. Generate both textures and PBR on each final part

After the untextured assembly fit is verified, retopology and the final initial UV layout are approved, process each part as follows:

1. Generate a base color with the **Remove Lighting** toggle enabled. Retain the output as the neutral material basis.
2. Generate a second version with Remove Lighting disabled. Preserve it separately as a source of additional stylized detail, not as the material to ship on its own.
3. Produce the PBR set (at minimum base color, roughness, metallic and normal). Inspect the delivered files, not just a thumbnail. Retain the two base-color passes and the maps for later refinement.

For the MCP use two separate `tripo_texture_model` operations with `delight=true` and `delight=false` respectively. Use the same approved part and compatible UV layout, same intended appearance/reference and texture resolution; each task needs its own stable idempotency key and output model/receipt. Do not overwrite or lose the first pass when creating the second. Use `tripo_generate_pbr` after both passes; the guide does not specify the underlying task ID, so use the delivered clean-texture model where the current tool supports it. Verify the actual UV correspondence and preserve the matching PBR maps. If the outputs differ in topology or UVs, map/project them onto the agreed final part and verify alignment before compositing. Do not pretend separate generated passes necessarily share a UV layout.

Complete stages 2–4 for all reference parts, including the early fit checkpoint before their texture work, then proceed to final assembly. A single texture pass or base-color-only output is a reduced workflow, not an exact reproduction of the tutorial. Asset suitability/plan entitlements and the intended texture resolution determine charges; no automatic retries.

## 5. Assemble the character in Blender (or the selected DCC)

Export the model parts and both texture passes/PBR maps, or use the official DCC bridge if available. Prefer an exchange format that preserves editable topology and materials; inspect the imported objects. Bring the textured parts into the previously verified editable gray assembly frame, restore the recorded transforms, and compare scale, placement and silhouette to the full reference. Confirm the textured outputs still fit and preserve the validated geometry/UVs. Keep the intended objects separate. Review each part's mesh and UV layout; fix flaws, offsets, hidden interfaces and inconsistent symmetry. Ensure intentionally symmetric areas, particularly the head in the guide's stylized example, are symmetric; do not eliminate deliberate asymmetry. If any geometry or UV correction invalidates a pass, transfer or regenerate only the affected maps with approval. Preserve both input and corrected scene. Do not use a destructive join to hide fit problems.

## 6. Refine the generated materials

In Substance 3D Painter, as used in the tutorial, or a user-authorized equivalent compositing/painting workflow, layer the second (lighting-included) pass above the neutral one. Use selective blending/masking to retain wanted surface information and stylistic detail while avoiding environmental illumination as permanent material color. Inspect the result against the reference and in multiple lighting conditions. Refine the associated metallic, roughness and normal maps to be coherent with the revised base color; fix seams, artifacts and color-space/channel conventions. Keep source layers editable or reproducible and export the final matched texture maps. Generated materials are inputs to this refinement step; do not mark the asset complete at initial texture generation.

Equivalent tooling is acceptable because the guide permits it, but silently omitting this compositing/refinement step is not. Do not purchase or install a subscription application just to follow the example.

## 7. Rig, validate, and deliver the asset

For a playable or animated character, create or reuse one compatible shared skeleton and choose an appropriate rigging method. The guide shows animation adjustments but does not publish a specific rig, bone hierarchy or skin-weight algorithm. Validate real deformation, rigid attachments and intended motions; do not claim auto-rig alone proves them. Avoid creating unrelated skeletons for different clothes or armor. Static assets need no character rig unless requested.

Render and review the assembled asset against the reference and the verified gray assembly. Package the editable DCC file, source/dependencies, textures, appropriate exchange files and animations as requested. For the specified engine, import the actual delivered files and verify scale, skeleton/materials, part identity, pivots, and representative motion. A packed .blend alone is not proof of direct compatibility. Report what cannot be run rather than claiming successful verification. Finish at the usable asset: level building, cinematic production and additional scene asset sourcing are outside the skill.

## 8. Troubleshoot without silently changing the recipe

- Detail is absent: reassess whether a finer reference split is necessary; use increased geometry or texture resolution/Ultra on suitable parts only when justified, permitted and available. Do not make 8K a universal requirement.
- Stylized face looks overworked: use the standard HD quality setting rather than adding fine geometry.
- Poor unseen side: use reliable additional angular references/multiview rather than pretending the single image constrained it.
- Baked shading is visible in game: preserve neutral base color and use the second pass only as a controlled detail layer.
- HD triangles are expected; for quad editing use the P2 retopology step with a quad-preserving format. If the mesh is too expensive for the actual game target, revise its density based on the rendering and motion evidence.
- Export or Smart UV denied: verify the actual subscription/allowance and stop or request an explicit adaptation. MCP does not inherit Studio free trials or promotions.
- Parts do not fit: return to the registered views and high-risk interface check, reconcile the transforms and repair the actual geometry before moving forward. Recheck UVs after corrections.

## Completion evidence

For every part, report the registered reference/masks and reassembly evidence, generated/retopo result and UV evidence, pre-texture gray fit and recorded transforms, both exported texture passes, PBR map set, corrected DCC object and refined final material. Where applicable, add the assembled rig/pose evidence and actual engine import. Keep a stage ledger: **done with evidence**, **blocked**, **user-approved deviation**, or **not requested**. Read the [validation reference](validation.md) and [Studio adapter](tripo-studio.md) for precise file/task handling. A documentation/schema review or synthetic Blender test is not a live end-to-end pass of Tripo or Unreal.
