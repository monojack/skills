# Registered reference preparation and assembly fit

Use this for multipart assets created from artwork, whether extraction happens in Tripo Studio or another available tool. The goal is separately generated parts that reconstruct one coherent object. This is a production check added to the Tripo guide, not a claim that the guide explicitly describes it.

## A. Establish the design frame

For a fixed design, start with the approved assembled reference and rest pose. For a reusable system, align dependent artwork to the [independent foundation](production-planning.md#establish-the-foundation-before-dependent-parts). Use matching existing artwork first. Add coherent orthographic or engineering views when needed. Check new views together for unexpected changes in pose, proportions, handedness, fastener count and design. A generated turnaround is a hypothesis. Resolve inconsistencies before treating it as a modeling target.

Register camera direction, projection, shared origin, baseline, unit scale and persistent landmarks. For a character these include the anatomical crown, shoulders, elbows, waist, hips, knees and soles. For a mechanism use joint axes, bolt patterns and mating edges. Mark estimates and use the same normalized frame across parts when physical dimensions are unknown. Preserve untouched sources and record crop, uniform scale and translation for working copies.

Create a part manifest with stable semantic IDs (for example left shoulder pauldron, right shoulder pauldron, torso garment, undersuit), fixed/rigid/deforming/swappable role, parent or skeleton, dimensions, attachment landmarks and intended clearance, expected view list and any occlusion/uncertainty. A garment under armor and a continuous skin mesh are not arbitrary rigid fragments. Mark which components have separate source and runtime identity.

### Dimensioned previews

For a known or proposed vertical dimension, identify two landmarks in the same registered projection. Record the two zero-based pixel rows from the top of the displayed image and the physical distance between them. Compute units per pixel as distance divided by the row difference. Compare a second measurement and corresponding landmarks in each view. Label inferred endpoints. Use a shared ruler only for aligned views at the same scale.

The optional [reference scale helper](../scripts/reference-scale.py) adds rulers in the margins of a new PNG. Use a single view or aligned sheet. This example spans 120 mm between rows 40 and 640. Replace the values with the actual landmarks and units.

```sh
uv run scripts/reference-scale.py sheet.png review.png --top 40 --bottom 640 --height 120 --unit mm --step 10
```

Run from the skill folder. Alternatively use Python with Pillow installed in the active environment (`python -m pip install Pillow`). Keep the unannotated source for modeling. The helper does not detect landmarks, calibrate perspective, or verify a 3D measurement.

### Sensible view defaults by component

Choose views **per part**, not one blanket rule for the entire character. These are starting recommendations; adapt to the intended art style, prominence, shape complexity, visibility in gameplay and attachment/rigging requirements.

| Part | Recommended starting point | Why |
| --- | --- | --- |
| Prominent/hero head or likeness-sensitive face | Multiview (front, profile, rear; both sides if asymmetric) | Profile, jaw, ears and skull shape materially affect silhouette and character identity. |
| Simple stylized head with uncomplicated silhouette | Single clear view | Extra views may not add useful constraints; escalate if identity, asymmetry or hidden shapes matter. |
| Hair | Multiview | Back and side silhouette, volume and hairline must match the head; it may wrap differently around the skull. |
| Armor, articulated plates and complex clothing | Multiview (front, rear and side views as appropriate) | Back detailing, seams, thickness, openings, attachment points and joint clearance cannot reliably be inferred from the front alone. |
| Small, simple accessories or clearly understood symmetric props | Single clear view | Additional views are usually unnecessary unless hidden backs or mating surfaces are important. |

Use reliable existing views before synthesizing more. The agent should classify the parts, include the chosen view count and reason in the part manifest, and group any worthwhile exceptions or missing-view decisions into one concise proposal for the user rather than asking separately for every part. Stay within the active review stage and authorized scope. Ask before generating missing views when that would materially affect the design, incur unapproved charges, or require authorization for another tool. Do not invent extra views merely to satisfy the table, and do not treat an insufficient single view as acceptable just because the part's class usually uses one. Recheck generated views against the registered full asset before sending them for 3D generation.

## B. Extract, preserve, and complete

Use the available approved workflow: Studio Character Extraction/cutout, Codex's [official imagegen skill](https://github.com/openai/skills/blob/main/skills/.system/imagegen/SKILL.md), an equivalent image-editing tool in Claude, or a deterministic local mask/crop tool. For visible pixels prefer masks derived from the approved original rather than regenerated artwork. Segmentation tools identify visible regions, but cannot supply hidden surfaces. Review and correct masks by semantic part, including thin edges, cutouts, hair strands, gaps and neighboring geometry. Coordinate software is used for cropping, compositing, measurements and alpha extraction; use image-editing/generative tools only for necessary design completion or visual edits.

Maintain a full-size, registered transparent cutout/mask for each visible part and view (same registered canvas, transform, scale and orientation). Keep exact crop boxes, padding and any resize transform in the manifest. When the generator requires a tightly cropped input, derive it from the completed, registered isolated-object image, not the visible-only mask; preserve aspect ratio, retain adequate margins, and keep compatible scale across the views of that part. Do not submit a multi-part collage as one individual part. Never assume a provider preserves the crop scale, orientation, origin or physical dimensions in its mesh output.

### Complete the isolated object, not just its visible silhouette

The registered mask is evidence of what was visible in the assembled artwork, **not automatically a generation-ready part reference**. For every intended component and each requested camera angle, imagine removing all the other components while leaving this one in place. Determine which of its own surfaces would now be visible (including behind openings, undersides, returning edges, thickness, lining and mating surfaces). Reconstruct those newly revealed surfaces in the very same view; merely providing other exterior angles does not repair an incomplete front view. First use the other approved views and attachment constraints, then use an available image-editing/generative tool or controlled design work to complete what cannot be observed. Mark inferred geometry and appearance as hypotheses. Do not assume the provider will correctly infer omitted surfaces from a blank mask.

**Hair example:** a front-view cutout of worn hair often leaves a face-shaped transparent hole. For the isolated hairstyle, remove the head but depict the inner scalp-facing/rear hair volume that would be visible behind the bangs and side locks, with appropriate occlusion, curvature, thickness and strand/lock continuity. The opening where the face/neck fits may still be open in 3D; do not fill it with a flat slab, invent a face or scalp, or create hair across a genuinely unobstructed gap. Preserve the observed hairline and outside silhouette and fit the completed interior to the approved head. Side/rear exterior views alone do not excuse leaving this inner surface blank in the front-view reference.

**Open garment example:** a vest, collar, mantle or jacket may have two front flaps separated by the removed body. If the garment has a continuous back panel, its inside lining/back surface should be visible through the opening from the front when the torso is removed. Show the real thickness and shape of the opening and seams; do not depict two disconnected flaps unless the original design actually calls for them. The same principle applies to boots, helmets, armor shells, bags and other hollow parts with occluded interiors, where relevant to their design.

Preserve observed boundaries, fastener positions, pose, material and proportions while completing only what the occluder hid. For interfaces hidden even after removing adjacent components, use a targeted inside/underside or section reference or a dimensional blockout when useful; keep it labelled as supporting evidence and only pass supported angles to model-generation tools. A surface invisible from a given angle does not need to be painted into that image. Maintain separate original visible masks and completed isolated-object references. When the original is already a complete isolated view, do not gratuitously regenerate it. Real holes/gaps that reveal the background must remain open; the distinction is whether sightlines would hit another surface of the same isolated component or the background.

## C. Check the reference package before 3D generation

Build an actual per-view reassembly/contact sheet using the registered masks or transparent layers on the original canvas. Overlay the source or toggle it on and off; verify the assembled silhouettes and landmarks, intended overlaps/occlusions and paired left/right parts. Compare the same physical seam, mount or prominent feature across the pertinent views. The parts should cover the intended visible reference without unexplained gaps or duplicate foreground geometry. Inspect the completed **isolated-object references** individually at each angle (especially inferred backs, inner surfaces and connectors). Reject a face-shaped, torso-shaped or other occluder-shaped blank region if a surface of that same component should be visible behind it. Conversely reject invented fill across a real opening. If the actual visibility is unclear, inspect the other views or an available permitted blockout, document the uncertainty and correct the reference before moving forward. Use the visible-mask composite to check alignment, and the completed images to check standalone construction; a convincing reassembly of masks does not prove the generation inputs are complete. Record intended hidden overlaps instead of requiring a flat image to show every surface. Use visual and measurable project-specific checks; there is no universal pixel tolerance.

For example, the same shoulder guard should retain the shoulder joint location, upper arm clearance and strap/mount position in all views. The isolated guard must not accidentally include the upper arm, and an invented inner surface should agree with the torso/arm outline. Save the original, registered views, component references/masks, overlay/contact sheet, dimensions and attachment ledger. If discrepancies are material, revise only the affected view or part. Do not launch paid geometry tasks on an unresolved reference package.

### Default human review of the completed split

Follow the [review checkpoints](approval-workflow.md). By default, after checking the references, pause for one decision on the complete split for the agreed batch before making any of its meshes. For an explicitly staged job show the overall dependency plan, current parts and deferred scope. For a single full assembly cover every planned component together.

Present the following evidence.

- Show the original and registered reference beside the labeled reassembly and the actual isolated views for every extracted component. Include additional angles and identify inferred surfaces. For parts derived locally from geometry, show available dimensions and construction plans. Do not invent provider inputs or claim a dependent surface is complete before its base exists.
- Summarize the manifest, including stable IDs, reasons for separation, intended joins and independent identities, attachment interfaces, unresolved assumptions, views, methods and reasons. Include [itemized costs](modeling-strategy.md#route-and-cost-record), capabilities, constraints and exclusions for proposed provider work.
- Ask whether the split is correct or needs changes. A combined decision may cover design, input sharing and spend only when each is explicit. Honor previously recorded approvals and scoped waivers. Repeat the checks on revised parts and affected neighbors. Keep technical validation even when human review is waived.

## D. Early 3D fit checkpoint before material charges

After the applicable split review, create a neutral common assembly frame in Blender or the chosen DCC. If the asset is complex, block out the overall silhouette and mating regions with clearly temporary neutral geometry as a dimensional reference, or use an existing verified base body/assembly. This blockout is a validator, not a shipped replacement asset.

Where the asset uses an independently reusable foundation, first verify its actual untextured geometry against the approved design frame and record the stable physical dimensions/landmarks/interface before fitting dependent pieces. A reference image or temporary blockout is not proof of correct final base geometry. Where changes to the foundation itself are needed, resolve the foundation discrepancy and revalidate affected dependencies instead of reshaping it to fit equipment. After generating geometry for a representative high-risk part and its neighbor, export those actual parts and place them in the common frame. Match independently measured landmarks, dimensions, and attachment interfaces rather than the provider's automatically centered coordinates. Run the same check across the intended assembly as geometry becomes available; keep each part ID and its saved source-to-assembly transform. Do not non-uniformly deform a part simply to make its bounds match a sketch; repair the actual geometry when required and document justified corrections.

For the approved retopologized parts, import the untextured results and compare with the high-detail sources and assembly target. Render front/side/back and relevant closeups in neutral gray, inspect the wireframe and actual joint/pivot/clearance geometry. Check gaps, unintended intersections, incorrect scales, shared seams, thin regions, and silhouette at gameplay-relevant angles. Test intended simple articulation or extreme-pose clearance if feasible even without final rigging; a blockout pose is not proof of final deformation. Confirm final topology and UV ownership after any correction before the dual texture passes. If local geometric/UV edits are required, use the actual corrected source for subsequent texturing; if Studio reimport or provider processing changes UVs/parts, verify again. Do not waste credits texturing parts that already fail fit. Prefer a local alignment/repair when it can faithfully fix the problem; ask before paid regeneration.

Save the assembled gray DCC scene, matched view and closeup evidence, transform/measurement ledger, and result per part (passed, needs correction, unresolved). For assets with an approval gate at gray assembly, show this evidence and stop before dependent finish work until approved or explicitly waived. Recheck the final textured and rigged assembly later using the same frame and intended motions. A 2D composite alone is not proof of 3D fit, and a 3D gray fit is not proof of final rig performance.

This workflow requires no specific external segmentation model, paid image subscription, or engine setting. Choose suitable available tools and check their current capability. Do not guarantee automated extraction/reconstruction or exact geometry from a single image.
