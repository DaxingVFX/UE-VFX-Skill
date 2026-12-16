# Handoff · VFX Concept Art and Motion Design for Niagara

> This English version is a direct translation of the Chinese original. It has not been verified.

`$vfx-concept-to-niagara` breaks down concept art, storyboards, and motion references into 3D structures, independently moving elements, timing, rendering methods, and material changes. The current source version is **v1.6**.

[Skill entry point](skills/vfx-concept-to-niagara/SKILL.md) · [Technical changes from v1.2 to v1.6](CHANGELOG.md)

[English ZIP](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/vfx-concept-to-niagara/releases/vfx-concept-to-niagara-v1.6-en.zip) · [English source archive](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/dist/vfx-concept-to-niagara-v1.6-en-source.zip) · [Original Handoff v1.6 release](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## Co-authors

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

All three authors contributed equally to design discussions, development, and iteration. The order of the names carries no significance. The team used AI to assist with development and review and is responsible for technical decisions and release approval.

## Installation

Copy the entire `skills/vfx-concept-to-niagara/` directory from the source or extract one of the packages below. The installed entry point is `$HOME/.agents/skills/vfx-concept-to-niagara/SKILL.md`. When switching versions, keep a separate copy of the previous version to avoid mixing their reference files.

| Package | Contents |
| --- | --- |
| `vfx-concept-to-niagara-v1.2-en.zip` | Entry point, invocation settings, and 5 topic guides |
| `vfx-concept-to-niagara-v1.6-en.zip` | Entry point, invocation settings, and 15 topic guides |

## Usage

> Use $vfx-concept-to-niagara to break down this sketch. Distinguish visual evidence from design inferences. Explain the main shape, movement, rendering method, and verification approach for each stage. Leave the project untouched for now.

| Task | Start here |
| --- | --- |
| Composition and color | [Visual hierarchy](skills/vfx-concept-to-niagara/references/visual-hierarchy.md) · [Value and color](skills/vfx-concept-to-niagara/references/color-value.md) |
| Space and motion | [3D structure](skills/vfx-concept-to-niagara/references/spatial-design.md) · [Timing design](skills/vfx-concept-to-niagara/references/timing-design.md) · [Niagara implementation](skills/vfx-concept-to-niagara/references/niagara.md) |
| Textures and rendering | [Hand-painted textures](skills/vfx-concept-to-niagara/references/textures.md) · [Shaping with materials](skills/vfx-concept-to-niagara/references/material-shaping.md) · [Renderers and material slots](skills/vfx-concept-to-niagara/references/renderers.md) |
| Diagnosis and revision | [Visual discrepancies](skills/vfx-concept-to-niagara/references/visual-diagnosis.md) · [Combat readability](skills/vfx-concept-to-niagara/references/combat-readability.md) · [Retesting under the same conditions](skills/vfx-concept-to-niagara/references/art-review.md) |

During design, distinguish what is explicitly stated, what is observable, what is inferred, and what needs verification. When working with `game-vfx`, hand over the visual targets, rendering choices, features to preserve, and retest conditions. Keep project operations within the authorized scope.

## References and project operations

The joint credit above covers the team's original work in Handoff V1.2–V1.6. Rights to the concept art, storyboards, and reference videos belong to their respective rights holders. Before handing a plan to another tool for project work, confirm the target project, which assets may be modified, and what must be preserved.
