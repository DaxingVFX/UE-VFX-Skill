# UE VFX Skill · English downloads

> This English version is a direct translation of the Chinese original. It has not been verified.

[Installation instructions](README.md#download-and-install) · [Original releases in Chinese](https://github.com/DaxingVFX/UE-VFX-Skill/releases)

Jointly designed, developed and iterated by [Alex_yu](https://github.com/Alexyu-boy), [DaxingVFX](https://github.com/DaxingVFX) and [moyksk001](https://github.com/moyksk001). All three contributed equally and are listed in no particular order.

## Unreal VFX v4.1.1

### What changed

A stale readback containing an error from an earlier batch could incorrectly block the current stage. The primary-layer check and final acceptance now check the batch ID first. Missing or mismatched IDs cause the record to be rejected without changing the current stage. Errors in the current batch still stop progress and require another check.

**Upgrading.** Keep the original version for work in progress. A changed script fingerprint can interrupt the workflow. For new tasks, extract the package and place the `unreal-vfx` folder containing `SKILL.md` in `$HOME/.agents/skills/`. Enable only one version at a time. Back up your project before making changes.

| Skill | English installer | English source archive |
| --- | --- | --- |
| Unreal VFX v4.1.1 | [Download ZIP](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1-en.zip) | [Source](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1-en-source.zip) |
| Handoff v1.6 | [Download ZIP](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6-en.zip) | [Source](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6-en-source.zip) |
| Guiyue Free for v5.7.2 materials | [Download ZIP](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free-en.zip) | [Source](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free-en-source.zip) |

Handoff and Guiyue Free were unchanged in the original v4.1.1 update. The Guiyue index contains no material assets.

### Scope of previous checks on the Chinese release

- The original v4.1.1 passed six batch regression tests and 89 existing offline checks covering 104 combinations of shapes and actions.
- The original v4.1.0 was used to complete a six-second Niagara and Sequencer shot in UE 5.9.0 (CL 61469031), with 13 systems and 22 component bindings. That shot was not rendered again for the script fix. Check your current editor against the [compatibility notes](Unreal-VFX-skill/skills/unreal-vfx/references/ue-compatibility.md).

These results apply only to the original release. The English packages have not been tested.

## Initial release and earlier versions

Each Skill can be installed on its own. Download the installer for the version you want. The source archives include project documentation. GitHub's automatically generated source archives are snapshots of the repository.

- [Unreal VFX v4.1.0 installer](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/unreal-vfx-v4.1.0-en.zip) · [v4.1.0 source](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/unreal-vfx-v4.1.0-en-source.zip) · [All Unreal VFX installers](https://github.com/DaxingVFX/UE-VFX-Skill/releases)
- [Handoff v1.2 installer](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.2-en.zip) · [All Handoff installers](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)
- [Guiyue Free installer](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free-en.zip) · [Source archives](https://github.com/DaxingVFX/UE-VFX-Skill/releases)

The team confirms permission to redistribute `inspect_channels.py`, `uv_arc.py` and `find_textures.py` from `game-vfx`. The original notices remain in the packages. This clarification supersedes earlier statements about redistribution of those three scripts. Third-party content retains its original credits and applicable licenses. See [license and scope](README.md#license-and-scope).
