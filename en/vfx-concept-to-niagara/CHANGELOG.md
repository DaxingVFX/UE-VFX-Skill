# Handoff Technical Changelog

## v1.2 → v1.6

| Module | Files in v1.2 | Files in v1.6 | Added | Modified | Removed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Entry point and invocation settings | 2 | 2 | 0 | 2 | 0 |
| Topic guides | 5 | 15 | 10 | 5 | 0 |
| Total | 7 | 17 | 10 | 7 | 0 |

This comparison uses relative paths and file contents from the two original `vfx-concept-to-niagara` packages. All changes are net differences between the two versions.

## Entry point and responsibilities

- [SKILL.md](skills/vfx-concept-to-niagara/SKILL.md) retains the full workflow for reading images, inferring motion, planning 3D structure and timing, designing textures and materials, and layering in Niagara. Version 1.6 adds a reference index organized by artistic problem, with dedicated sections on renderer selection and animated material shapes.
- Reviews start with the discrepancy that has the greatest effect on recognition or impact. Record the visual evidence, features to preserve, and retest conditions. When working with `game-vfx`, follow the project workflow for structural changes and asset writes.
- [agents/openai.yaml](skills/vfx-concept-to-niagara/agents/openai.yaml) updates the short description and default prompt. For gameplay footage, it also asks for the main discrepancy and a way to retest it. The project remains read-only by default.

## New topic guides

| File | Additions |
| --- | --- |
| [visual-hierarchy.md](skills/vfx-concept-to-niagara/references/visual-hierarchy.md) | Determine the main shape, negative space, shifts of attention, and shared features of an ability set for each viewing distance and action phase. |
| [color-value.md](skills/vfx-concept-to-niagara/references/color-value.md) | Compare the value, area, saturation, and duration of adjacent color masses. Use grayscale, color, and views before and after bloom to distinguish occlusion, excessive brightness, and hue loss. |
| [combat-readability.md](skills/vfx-concept-to-niagara/references/combat-readability.md) | Locate the first misreading of source, direction, range, or timing under overlapping effects, camera changes, and changes in graphics quality. |
| [timing-design.md](skills/vfx-concept-to-niagara/references/timing-design.md) | Separate footage time, event time, and particle age. Compare peak order, the middle of curves, and handoffs between movements across speed, angular velocity, size, brightness, and visibility. |
| [renderers.md](skills/vfx-concept-to-niagara/references/renderers.md) | Distinguish independent particles from multiple draws of a shared simulation. Add checks for Sprite facing, Mesh reuse, per-slot material overrides, unintended fallbacks, and renderer migration. |
| [material-shaping.md](skills/vfx-concept-to-niagara/references/material-shaping.md) | Choose a trackable shape and stable regions first. Design strokes, openings, breaks, and remnants according to the direction of force, then implement intermediate forms through texture and motion. |
| [material-response.md](skills/vfx-concept-to-niagara/references/material-response.md) | Trace visible features back to material parents, branches, channels, and effective ranges. Distinguish inactive inputs, changes too subtle to see, and changes concealed by compositing. |
| [visual-diagnosis.md](skills/vfx-concept-to-niagara/references/visual-diagnosis.md) | Choose a single-variable comparison at the first moment of divergence. Use observations to distinguish shape, motion, material, and camera factors. |
| [design-comparisons.md](skills/vfx-concept-to-niagara/references/design-comparisons.md) | Separate evidence from concept art, storyboards, and motion references. Compare timing options with the same assets. Keep counterexamples and the conditions that would change the judgment. |
| [art-review.md](skills/vfx-concept-to-niagara/references/art-review.md) | Distinguish concept review, in-engine review, version comparison, and authorized revisions. Align shots, viewing distances, exposure, events, and time. Record gains, losses, and remaining discrepancies separately. |

## Revisions to existing guides

| File | v1.2 baseline | v1.6 revisions |
| --- | --- | --- |
| [case-study.md](skills/vfx-concept-to-niagara/references/case-study.md) | Twin-line ground feedback, openwork sphere, ink arc, and crystal fragments | Track visual hierarchy and features to preserve through flight, impact, charge, burst, and disintegration. Add the prototyping and retesting sequence for an ink arc moving from a full stroke to a broken one. |
| [spatial-design.md](skills/vfx-concept-to-niagara/references/spatial-design.md) | Camera, scale, anchors, occlusion, and UVs | Identify independent motion units first. Choose a rendering method by facing, shared simulation, and material slots. Specify how to conform to flat, sloped, and undulating ground. |
| [textures.md](skills/vfx-concept-to-niagara/references/textures.md) | Texture elements, channel packing, direction, and import checks | Add checks for near and far views, hard and soft edges, tiling repetition, and atlas bleeding. Sweep grayscale thresholds to check the order in which narrow bridges break, holes open, and stroke tips persist. |
| [material-edges.md](skills/vfx-concept-to-niagara/references/material-edges.md) | Main pattern, masks, distortion, dissolve, and dynamic inputs | Trace each final material slot back to the dedicated instance and its parent. Separate distortion weight, texture offset, and dissolve threshold. Test constants first, then check the Niagara dynamic input index, component, and write stage. |
| [niagara.md](skills/vfx-concept-to-niagara/references/niagara.md) | Triggers, particle age, paths, and independent simulation | Move timing decisions into the guide on multi-attribute curves. Add single-variable tests with simplified shapes, spawn and stop conditions for splitting groups of flying strands into particles, and checks for the actual material in use. |

## Installation compatibility

Both versions use the invocation name `$vfx-concept-to-niagara` and install to `vfx-concept-to-niagara/`. The v1.6 entry point links to the new guides. Upgrade `SKILL.md`, `agents/openai.yaml`, and the entire `references/` directory together. Neither package includes engine plugins, executable scripts, or material assets.
