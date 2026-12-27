---
name: multipart-game-asset
description: Plan, create, recover, and validate independently editable 3D game asset components from concept art or existing meshes. Use for multipart characters, armor, articulated props, detachable or swappable equipment, rig-ready topology, and the Tripo Studio H3.5/P2.0 reference-first character tutorial, including topology, two-pass texturing, Blender assembly, rigging and engine handoff. Not needed for ordinary single-piece props.
metadata:
  version: "0.3.5"
---

# Multipart game assets

Build the intended object, not just a convincing image of it. A single file can contain many objects; separate material slots or disconnected islands alone do not prove that functional parts can move, deform, or be swapped. Preserve editability and validate the actual assembled asset.

This skill complements provider-specific skills and game-engine workflows; it does not replace them. Tripo, paid services, a particular renderer, and any engine toolkit are optional. Respect the project's chosen style, target platforms, fidelity and performance requirements; do not assume a workstation, a universal polygon count, or a particular technique. Check current official documentation and available tool capabilities when choosing methods.

## Select the workflow

**For a new multipart asset from reference artwork using Tripo Studio, follow [the asset-creation guide recipe](references/tripo-character-guide.md) first.** This is the primary workflow for the skill and the required sequence when the user requests the Tripo H3.5/P2.0 guide or a faithful reproduction of it. Read that recipe and [the Studio tool adapter](references/tripo-studio.md) together. The recipe controls the order, per-part model choices, UVs and two texture passes, with registered reference preparation and an early untextured fit checkpoint added to catch incompatible parts; do not silently substitute the more flexible general workflow, skip a pass, merge the parts, or replace a missing Studio operation with a different service. Report an actual capability/entitlement gap and ask before deviating. Where the guide is silent, use the validation guidance for implementation decisions.

For existing meshes, static props that do not need the full recipe, another provider or an explicitly requested alternative, use [the general multipart workflow](references/general-workflow.md). This alternative exists to avoid forcing subscription tools or character-specific choices on unrelated assets; it does not override the guide route.

**For both routes:** when preparing component references, read [registered reference and assembly fit](references/reference-registration.md). Check the actual completed isolated-object views (not only the masks), including surfaces revealed by removing adjacent parts; then obtain the user's approval of the complete newly extracted component split before any 3D generation by default. If they explicitly opt out of human validation, validate autonomously within the authorized scope; check actual untextured part fit before paid texturing. Understand the requested motion and visual reference, record intended named functional parts, preserve a common scale/rest pose and separate editable source, and check the actual geometry, UV/materials, rig, poses and exchange files. Read [validation and pilot checks](references/validation.md). Confirm the account's plan, permitted inputs, export access and estimated credits before any authorized paid stage; no automatic chargeable retries. Do not claim a live generation or engine check unless it actually ran. Scope is asset creation, refinement, rigging where relevant, and delivery/engine verification. Scene construction and cinematics belong to other workflows.
