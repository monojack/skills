# Interchangeable wearables

Use when garments or equipment must swap. Apply the same compatibility logic to replaceable covers, modules and attachments where relevant. Match the requested source or runtime scope.

## Plan each supported combination

Record which items coexist, which replace others, where they attach, the order of layers, coverage and clearance, and what becomes visible when an item is removed. Keep independently replaceable pieces separate in the editable source and at runtime where required. Preserve the full base, including surfaces that a different outfit exposes.

For example, if upper and lower pieces swap independently and the design calls for default underlayers, test these states.

| Configuration | Expected visibility |
| --- | --- |
| Default | The intended upper and lower defaults are visible. |
| Upper replacement only | The replacement hides the upper default if they conflict. The lower choice stays unchanged. |
| Lower replacement only | The lower default yields independently. The selected upper stays unchanged. |
| Both replacements, then remove one | Each item follows its own coverage rule. The correct fallback returns only for the vacated slot. |

For a garment spanning several slots, test replacing just one occupied slot while the garment is on. Specify which conflicting pieces are removed or blocked and how each slot returns to its prior or default state. Keep intentional visible layering. Use the project's choices for underlayers, modesty, simulation and slot rules.

## Construct and test

- Fit replacements to the validated base. Derive close-fitting surfaces from a copy when helpful, then shape openings, seams, lining, thickness, folds and clearance independently. Preserve shared scale, bind transforms, attachments and compatible deformation where applicable.
- Keep removable details out of body geometry and materials, including normal maps, ambient occlusion, elastic marks and garment shadows. Hide covered body regions reversibly per configuration. Restore all newly exposed regions on swaps. Never delete skin needed by another supported outfit.
- Check the least and most covering supported configurations and mixed states on the untextured assembly. Inspect openings, exposed side and rear surfaces, intersections, unwanted underlayer edges, gaps and missing body regions.
- Repeat on the finished materials and in relevant poses. When live swapping is required, equip, replace and remove items during movement in the target environment. Record combinations actually exercised and failures. Distinguish a design matrix, a static fit check and a successful runtime test.
