# Registered reference preparation and assembly fit

Use this for multipart assets created from artwork, whether extraction happens in Tripo Studio or another available tool. The goal is separately generated parts that reconstruct one coherent object. This is a production check added to the Tripo guide, not a claim that the guide explicitly describes it.

## A. Lock the assembled design

Start with the approved assembled reference and neutral/rest pose. For complex parts, establish a coherent orthographic turnaround, with front, back, left and right as needed, or additional engineering views for hidden interfaces. Use existing matching artwork where possible. If new views must be generated, condition them on the same approved reference, then inspect them jointly: no independent restyling, pose shifts, swapped left/right, altered fastener counts or invented redesigns. An AI-generated turnaround is a hypothesis, not a calibrated scan. Correct inconsistencies before treating it as a modeling target. A simple part with a clear single view need not have four manufactured angles.

Register the images in a common design frame: camera direction/projection, shared origin/baseline, intended real-world dimensions when known, consistent pixel-to-design scale, and persistent landmarks (for a character: head top, shoulders, elbows, waist, hips, knees, soles; for a mechanism: joint axes, bolt pattern, mating edges). Prefer project-defined dimensions; if unknown, label the proposed proportions as estimates and use the same normalized frame across parts. Do not silently stretch a view to force it to align. Keep original untouched views and registered working copies.

Create a part manifest with stable semantic IDs (for example left shoulder pauldron, right shoulder pauldron, torso garment, undersuit), fixed/rigid/deforming/swappable role, parent or skeleton, dimensions, attachment landmarks and intended clearance, expected view list and any occlusion/uncertainty. A garment under armor and a continuous skin mesh are not arbitrary rigid fragments. Mark which components have separate source and runtime identity.

### Sensible view defaults by component

Choose views **per part**, not one blanket rule for the entire character. These are starting recommendations; adapt to the intended art style, prominence, shape complexity, visibility in gameplay and attachment/rigging requirements.

| Part | Recommended starting point | Why |
| --- | --- | --- |
| Prominent/hero head or likeness-sensitive face | Multiview (front, profile, rear; both sides if asymmetric) | Profile, jaw, ears and skull shape materially affect silhouette and character identity. |
| Simple stylized head with uncomplicated silhouette | Single clear view | Extra views may not add useful constraints; escalate if identity, asymmetry or hidden shapes matter. |
| Hair | Multiview | Back and side silhouette, volume and hairline must match the head; it may wrap differently around the skull. |
| Armor, articulated plates and complex clothing | Multiview (front, rear and side views as appropriate) | Back detailing, seams, thickness, openings, attachment points and joint clearance cannot reliably be inferred from the front alone. |
| Small, simple accessories or clearly understood symmetric props | Single clear view | Additional views are usually unnecessary unless hidden backs or mating surfaces are important. |

Use reliable existing views before synthesizing more. The agent should classify the parts, include the chosen view count and reason in the part manifest, and group any worthwhile exceptions or missing-view decisions into one concise proposal for the user rather than asking separately for every part. Proceed autonomously with available references and the agreed scope/budget. Ask before generating missing views when that would materially affect the design, incur unapproved charges, or require authorization for another tool. Do not invent extra views merely to satisfy the table, and do not treat an insufficient single view as acceptable just because the part's class usually uses one. Recheck generated views against the registered full asset before sending them for 3D generation.

## B. Extract, preserve, and complete

Use the available approved workflow: Studio Character Extraction/cutout, Codex's [official imagegen skill](https://github.com/openai/skills/blob/main/skills/.system/imagegen/SKILL.md), an equivalent image-editing tool in Claude, or a deterministic local mask/crop tool. For visible pixels prefer masks derived from the approved original rather than regenerated artwork. Segmentation tools identify visible regions, but cannot supply hidden surfaces. Review and correct masks by semantic part, including thin edges, cutouts, hair strands, gaps and neighboring geometry. Coordinate software is used for cropping, compositing, measurements and alpha extraction; use image-editing/generative tools only for necessary design completion or visual edits.

Maintain a full-size, registered transparent cutout/mask for each visible part and view (same registered canvas, transform, scale and orientation). Keep exact crop boxes, padding and any resize transform in the manifest. When the generator requires a tightly cropped input, derive it from the registered master; preserve aspect ratio, retain adequate margins, and keep compatible scale across the views of that part. Do not submit a multi-part collage as one individual part. Never assume a provider preserves the crop scale, orientation, origin or physical dimensions in its mesh output.

When an exposed portion of a component is occluded, first use the other approved views. If reconstruction is necessary, create a separate completed reference of that component in the same orientation/shape, conditioning on the available views and mating geometry. Preserve visible boundaries, fastener positions, material and proportions; mark invented surfaces and inspect fit hypotheses across views. Do not erase an attachment or duplicate neighboring geometry just to make a nicer isolated image. Maintain distinct visible-extraction and inferred-completion versions rather than presenting generated pixels as observed evidence.

## C. Check the reference package before 3D generation

Build an actual per-view reassembly/contact sheet using the registered masks or transparent layers on the original canvas. Overlay the source or toggle it on and off; verify the assembled silhouettes and landmarks, intended overlaps/occlusions and paired left/right parts. Compare the same physical seam, mount or prominent feature across the pertinent views. The parts should cover the intended visible reference without unexplained gaps or duplicate foreground geometry. Inspect the completed cutouts individually (especially inferred backs, inner surfaces and connectors). Record intended hidden overlaps instead of requiring a flat image to show every surface. Use visual and measurable project-specific checks; there is no universal pixel tolerance.

For example, the same shoulder guard should retain the shoulder joint location, upper arm clearance and strap/mount position in all views. The isolated guard must not accidentally include the upper arm, and an invented inner surface should agree with the torso/arm outline. Save the original, registered views, component references/masks, overlay/contact sheet, dimensions and attachment ledger. If discrepancies are material, revise only the affected view or part. Do not launch paid geometry tasks on an unresolved reference package.

## D. Early 3D fit checkpoint before material charges

Create a neutral common assembly frame in Blender or the chosen DCC. If the asset is complex, block out the overall silhouette and mating regions with clearly temporary neutral geometry as a dimensional reference, or use an existing verified base body/assembly. This blockout is a validator, not a shipped replacement asset.

After generating geometry for a representative high-risk part and its neighbor, export those actual parts and place them in the common frame. Match independently measured landmarks, dimensions, and attachment interfaces rather than the provider's automatically centered coordinates. Run the same check across the intended assembly as geometry becomes available; keep each part ID and its saved source-to-assembly transform. Do not non-uniformly deform a part simply to make its bounds match a sketch; repair the actual geometry when required and document justified corrections.

For the approved retopologized parts, import the untextured results and compare with the high-detail sources and assembly target. Render front/side/back and relevant closeups in neutral gray, inspect the wireframe and actual joint/pivot/clearance geometry. Check gaps, unintended intersections, incorrect scales, shared seams, thin regions, and silhouette at gameplay-relevant angles. Test intended simple articulation or extreme-pose clearance if feasible even without final rigging; a blockout pose is not proof of final deformation. Confirm final topology and UV ownership after any correction before the dual texture passes. If local geometric/UV edits are required, use the actual corrected source for subsequent texturing; if Studio reimport or provider processing changes UVs/parts, verify again. Do not waste credits texturing parts that already fail fit. Prefer a local alignment/repair when it can faithfully fix the problem; ask before paid regeneration.

Save the assembled gray DCC scene, matched view and closeup evidence, transform/measurement ledger, and result per part (passed, needs correction, unresolved). Recheck the final textured and rigged assembly later using the same frame and intended motions. A 2D composite alone is not proof of 3D fit, and a 3D gray fit is not proof of final rig performance.

This workflow requires no specific external segmentation model, paid image subscription, or engine setting. Choose suitable available tools and check their current capability. Do not guarantee automated extraction/reconstruction or exact geometry from a single image.
