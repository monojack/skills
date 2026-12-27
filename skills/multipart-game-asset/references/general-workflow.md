# General multipart workflow

Use for existing geometry, direct DCC work, non-Tripo routes and approved adaptations. For hybrid projects, keep the guide recipe for the parts assigned to Tripo.

## 1. Design the parts before generating meshes

Apply [foundation, modeling and approval planning](production-planning.md) first. For a reusable body, chassis or module interface, establish the independent foundation before fitting dependent parts, and retain an approved dimensional reference. For fixed assemblies, use the assembled design directly when appropriate.

Inspect the concept, available views, gameplay and intended animation. If artwork exists, use its shape language, proportions, materials and construction as the visual target; do not invent a different style. Missing views are design hypotheses, not evidence. If no artwork exists, establish a coherent visual direction and useful reference views before detail work, according to the brief.

When creating multipart assets from artwork, follow [registered reference preparation](reference-registration.md) stages A–C. Make a compact part manifest. Each intentional part needs a stable name, reference/crop, role (fixed, rigid-moving, deforming, detachable/swappable), intended parent or skeleton, dimensions/rest pose, mating surfaces or pivot, proposed modeling route, and a concrete acceptance pose/action. Record which parts must remain separate in the editable DCC source and which must be separate at runtime. After the [applicable review](approval-workflow.md), prove the foundation and test the hardest interface with a representative neighbor.

Split only where there is an actual modeling, material, animation or gameplay reason. Preserve a coherent deforming body around joints; do not generate separate rigid limbs for a skinned character merely to get more meshes. Armor over a bending joint may require its own articulation, deformation, or clearance. Static decoration can belong to a larger mesh.

## 2. Choose a route per part

Treat hybrid production as a normal planning option. Assign only the operations a component actually needs, with a reason supported by its intended fidelity, geometry, fit, deformation, editability and cost. Follow [per-part modeling decisions](modeling-strategy.md). Verify the intended outputs and separate estimates for local and chargeable work. Exact tutorial requests still require approval for deviations.

- Reuse suitable, authorized existing assets or repair the current mesh first. For an existing monolith, inspect its object hierarchy and disconnected islands on a copy before buying another generation. Connected geometry may need semantic segmentation or manual reconstruction.
- Model dimension-sensitive mechanisms, interfaces, recurring pieces, and simple shapes directly when that yields better control.
- For a complex part with a clear isolated reference, generate that part individually. If the reference is an assembled object, extract separate part images first; inspect hidden and mating surfaces. Use consistent front/side/back views or an approved assembly blockout to keep all pieces in the same design and pose. Do not feed a collage of unrelated parts to a single whole-model generation.
- Use direct game-resolution generation when the silhouette/topology is adequate. Generate high-detail geometry first and retopologize only where the extra source detail matters. For an existing assembly, segmentation and completion generally precede destructive topology edits; retopologize each intended part individually or use a verified part-preserving operation.
- Keep original references, high-detail sources, and intermediate outputs. Avoid premature destructive joins, decimation, UV replacement, automatic reruns or retexturing.

If using Tripo Studio, read [references/tripo-studio.md](tripo-studio.md) for the actual tool handoffs, eligibility and known limits. Obtain approval for chargeable work and its anticipated stage/part cost before submitting if not already authorized; stop at the agreed scope or if eligible cost is unknown. A subscription is not blanket permission to spend credits.

## 3. Prove geometry and assembly

Export or import intermediate parts into the DCC (Blender Python/headless or interactive tools as appropriate). Establish a common unit scale, axes, rest pose and reliable transforms from reference landmarks or an assembly blockout, not independent auto-centered model proportions. Name objects and data; check actual topology, normals, disconnected or intersecting geometry, missing backs, mating interfaces, silhouette and pivots. Repair how parts fit before paying for final materials. Keep source geometry so the assembly can be corrected.

For foundation-dependent assets, validate the actual foundation geometry before committing to dependent fits. A later piece that does not fit is corrected against that foundation; do not distort approved geometry to rescue a failed accessory. Follow the [early 3D fit checkpoint](reference-registration.md#d-early-3d-fit-checkpoint-before-material-charges) before final texture spending. Render the assembled gray model from comparable angles and inspect wireframes near important joints. Review missing/invented details, gaps, silhouette and clearance; iterate only on the offending parts. When rigging, prioritize actual edge flow and deformation over a quad percentage. Match density to visible detail and target needs rather than the maximum supported count.

Apply the [untextured assembly review](approval-workflow.md) where applicable before finish work.

## 4. Finish surface and motion

Finalize topology and UVs before final texture work. Bake detail from matching high-resolution sources where useful; generated normal maps alone are not evidence of high-to-low baking. Retain the UV set used by final maps. If a provider modifies geometry, transforms, UVs or rigging, verify those before adopting its output; otherwise transfer only compatible maps to the approved mesh. Use the project's material style and correct map color spaces, normal conventions and channel packing. Inspect textures and seams in neutral and representative lighting.

When rigging is in scope, use one authorized, compatible skeleton for a deforming character with intentional weights and a shared rest pose. Attach rigid pieces at the appropriate pivots or sockets. Check auto-rig eligibility and inspect the output. Avoid unrelated skeletons for individual clothing pieces. Verify neutral and gameplay-relevant extreme poses, shared skeleton compatibility and any required swap or articulation. For interchangeable outfits or equipment, follow the [compatibility checks](wardrobe-system.md) across representative coverage, configurations and movement. Keep differently modeled parts in the same rig and material/scale conventions as applicable. Fix visible clipping, weight gaps and distorted seams; document intentional intersections.

## 5. Deliver and verify the actual asset

Read [references/validation.md](validation.md) for acceptance examples, DCC/engine roundtrip checks, and the live pilot protocol.

Apply the [appearance review](approval-workflow.md) when required. Save editable named DCC objects, meshes, applicable skeleton or pivots, source references and linked texture dependencies. Export exchange files and animation as requested. Verify the actual imported hierarchy, transforms, triangle-equivalent counts, UVs/materials, skeleton/weights and representative motion. A static asset does not need a character rig. A shared FBX that imports as one skeletal asset may be fine for a fixed outfit, but not when gameplay requires separately swappable components.

If an engine target is requested, validate the actual imported asset and a representative runtime interaction or animation, respecting that project's import settings and optimization decisions. Look at representative rendered frames, not just build success. Do not describe a DCC-only result as engine-verified. If a stage cannot be run, report that stage as unverified, with the evidence needed to finish.

Report the part manifest, selected routes, actual delivered files, observed counts/changes, motion and visual checks, remaining problems, and any provider tasks or charges. Save task/model/export IDs and receipts when applicable, not temporary signed URLs or credentials. Keep unapproved tasks out of the workflow.
