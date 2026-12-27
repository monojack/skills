---
name: multipart-game-asset
description: Plan, create, recover and validate independently editable 3D game assets from artwork or existing meshes. Use for fixed or customizable characters, clothing and armor swaps, articulated props, modular systems, hybrid modeling, or the Tripo Studio H3.5/P2.0 character workflow. Skip simple one-piece props.
metadata:
  version: "0.4.1"
---

# Multipart game assets

Build the functions the brief requires. Distinguish editable source parts from independently moving or swappable runtime parts. Verify the assembled asset in use. Material slots and disconnected islands alone cannot establish that it works.

## Start with the requested scope

- When the user asks only for an explanation, review or preview, provide it and stop there. Honor explicit limits on reuse, rigs, tools and later work. Feedback and approval of a single property do not approve a stage.
- For production, check the [design record and dependencies](references/production-planning.md) before extraction and update the record at each decision. Fixed assemblies can use the assembled concept. Establish a reusable body, chassis or module interface independently and fit dependent pieces to it.
- For interchangeable characters, follow [character foundations](references/character-foundation.md) before detailed outfit work and [wardrobe compatibility](references/wardrobe-system.md) when planning or validating swaps.
- Apply the [review checkpoints](references/approval-workflow.md) at the relevant stages. Respect prior decisions and scoped waivers. Keep design, permission to share inputs, and spending authority separate.

## Choose a workflow

Choose a [modeling method for each part](references/modeling-strategy.md). Share a scale, rest pose and editable assembly across methods.

- **New assets from artwork using Tripo Studio.** Read the [character recipe](references/tripo-character-guide.md) and [Studio adapter](references/tripo-studio.md) together. Use the recipe for the Tripo components. Preserve the prescribed sequence, model choices, UVs and both texture passes. For an exact tutorial request, obtain approval before any departure, including substituting local work. Report capability gaps before changing route.
- **Direct modeling, existing meshes, static props, other providers or approved adaptations.** Follow the [general workflow](references/general-workflow.md) for those parts, including the local parts of a hybrid assembly.

## Shared checks

When preparing component references, follow [registration and assembly fit](references/reference-registration.md). Inspect isolated surfaces revealed by removal as well as the reassembly. By default, obtain approval of the complete split for the agreed stage in one batch before creating its meshes.

Check current official documentation and available tools. Respect the project's platform, fidelity and performance targets. Verify plan, inputs, export access, estimates and authorization before paid work. No automatic chargeable retries. Validate the real untextured fit before finish work. Follow [validation and pilot checks](references/validation.md) for geometry, UVs, materials, motion, exchange and target-engine checks in scope. Report what actually ran and what remains unverified. Keep scene construction and cinematics separate.
