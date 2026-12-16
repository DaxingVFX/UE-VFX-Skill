# Unreal VFX Skill

> This English version is a direct translation of the Chinese original. It has not been verified.

Use `$unreal-vfx` to analyze references, build and revise Niagara effects in Unreal Engine, and arrange and review shots in Sequencer. The current source is **v4.1.1**.

[Production requirements](skills/unreal-vfx/SKILL.md) · [Usage guide](skills/unreal-vfx/README.md) · [Technical changelog](CHANGELOG.md)

## Co-authors

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

All three authors contributed equally to design discussions, development and iteration. Names are listed in no particular order. The team used AI to assist with development and review. The team is responsible for technical decisions and release approval.

[Download Unreal VFX v4.1.1 in English](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/Unreal-VFX-skill/releases/unreal-vfx-v4.1.1-en.zip) · [English packages](releases/) · [Original v4.1.1 release and source](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v4.1.1) · [Previous original releases](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## Installation

Copy the entire `skills/unreal-vfx/` directory from the source, or extract the selected `unreal-vfx-v<version>-en.zip`. The installed entry point is `$HOME/.agents/skills/unreal-vfx/SKILL.md`. Versions and languages share the same invocation name. Move the old version outside the skills directory before switching to avoid mixing files.

The first message in a new conversation must explicitly name `$unreal-vfx` and require strict adherence to its production workflow and technical specifications. Do not skip reference analysis, asset planning, production or acceptance checks. Before production, confirm the loaded name, version and path and read all applicable specifications in full.

## Modules

| Directory | Responsibilities |
| --- | --- |
| [references/core/](skills/unreal-vfx/references/core/) | Timing, layering and workflow selection |
| [references/art/](skills/unreal-vfx/references/art/) | Space, motion and transitions for a static drawing |
| [references/tech/](skills/unreal-vfx/references/tech/) | Main texture flow, UV distortion and noise control |
| [references/workflow/](skills/unreal-vfx/references/workflow/) | Production, acceptance and game adaptation |
| [references/](skills/unreal-vfx/references/) | Elements, actions, Niagara, materials and shots |
| [scripts/](skills/unreal-vfx/scripts/) | Workflow records, final video inspection, asset searches, channel and UV checks, texture processing |

## UE 5.9 compatibility

The team completed a six-second Sequencer shot with the original v4.1.0 in UE 5.9.0 (CL 61469031). After saving and reopening the project, the team checked compilation and stacks for 13 Niagara Systems and 22 component bindings. They inspected all 144 frames of the 1280 × 720, 24 fps render. This record covers only that shot and the tools used at the time. The original v4.1.1 workflow script fix passed offline regression checks. The shot was not rerun in the editor for that fix.

## Tools and dependencies

- Before production, follow the [UE compatibility notes](skills/unreal-vfx/references/ue-compatibility.md) to check the editor, project, available tools, parameters and write capabilities. Stop affected writes if a tool is unavailable and recheck after recovery.
- The [UE 5.9.0 (CL 61469031) migration table](skills/unreal-vfx/references/ue-compatibility.md#niagara) lists parameter changes for five Niagara interfaces. For example, `SetEmitterData` changed `emitter` to `emitterRef`. This table is for migrating old scripts only. It does not establish that every combination of tools and production workflows has been tested in the editor.
- The workflow checker uses the Python standard library. See [workflow checks](skills/unreal-vfx/references/workflow-gate.md) for instructions.
- `inspect_shot.py` needs a locally available `ffprobe`. `inspect_channels.py` needs Pillow. Use the tools relevant to the task.
- Guiyue material assets are distributed separately. Check the actual parents, switches and inputs of materials in the project before use.

## License and upstream notices

Original code and documentation the team has the right to license are covered by the [MIT License](skills/unreal-vfx/LICENSE-MIT.txt). Third-party code and materials retain their original terms.

The [original LICENSE](skills/unreal-vfx/LICENSE) and [third-party notices](skills/unreal-vfx/THIRD_PARTY_NOTICES.txt) preserve upstream attribution and license scope. An [English translation of the notices](skills/unreal-vfx/THIRD_PARTY_NOTICES.en.txt) is provided for reference.

Joint credit applies to the team's original work on V1–V4. Upstream work retains its original credits and licenses. The third-party notices document `UE-VFX-Production01_v1`, `game-vfx` and [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill). The team confirms permission to redistribute `inspect_channels.py`, `uv_arc.py` and `find_textures.py` from `game-vfx`. The team wrote the nine reference documents with matching names. Notes from before this clarification remain in the original source package.

Some tools write local files. Production may create, modify or save UE assets. Confirm the target project, permitted scope and safeguards before execution.
