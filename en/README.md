# UE VFX Skill

[简体中文](../README.md) · **English**

> **Translation notice**  
> This English version is a direct translation of the Chinese original. It has not been verified.

A collection of AI-assisted tools for making Niagara effects in Unreal Engine. Break down timing and movement from a reference video, or plan the shapes, materials, appearance and dissipation of an effect from a single concept drawing. Then build and review the result in the project.

## Showcase

<p align="center">
  <a href="https://www.bilibili.com/video/BV1yVC2zwE4h/"><img src="https://github.com/user-attachments/assets/f3546f2b-5e5b-4b48-a271-83d88e4e2284" width="736" alt="Three fireballs orbit, launch and strike in sequence"></a>
</p>

<p align="center">
  <strong>Triple Fireball</strong> · UE 5.9 · Niagara · Handoff v1.6<br>
  <a href="https://www.bilibili.com/video/BV1yVC2zwE4h/">Final shot and concept art (0:09)</a> · <a href="https://www.bilibili.com/video/BV1cUCQzCEkY/">Trailer (0:52)</a> · <a href="https://www.bilibili.com/video/BV1JdC9z2ESM/">Full release video (10:42)</a> · <a href="#download-and-install">Download and install</a>
</p>

<details>
<summary><strong>Inside Niagara · 49 seconds in the UE project</strong></summary>

**A closer look at one fireball from a different angle**

The camera unlocks at 00:02. At 00:09 we select a fireball, at 00:19 we inspect the trail material, and at 00:30 we look at the size and opacity curves in Niagara. Finally, we go back to Sequencer to see how the three launches are staggered.

https://github.com/user-attachments/assets/aac1ca9f-a336-45e8-a8c3-0e78e2afbc3a

**Final shot and four-panel concept · 9 seconds**

The first six seconds show the UE render. The last three show the AI-generated four-panel concept. The figure marks the character's position.

https://github.com/user-attachments/assets/3fe0a6bf-2ad1-48a8-94a9-cf58c109786e

</details>

<details>
<summary><strong>Iteration and review · Five water lotus versions, magic circle revisions and a gap in the flames</strong></summary>

**Water lotus · v2.0.1 to v2.1.5** · [Full video at 01:48](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=108)

As the water sphere drops, look for separation between the petals and the splashing droplets. At [03:00](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=180), compare the paths before and after lowering the sphere by 4.6 cm.

https://github.com/user-attachments/assets/64414708-a609-476f-84c3-a0ed396886b6

**Magic circle · First pass and two rounds of revisions** · [Full video at 03:43](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=223)

Follow the ray on the left to see where it turns and meets the other ray. The AI reviewers changed between rounds, so the scores are useful only for reviewing this example.

https://github.com/user-attachments/assets/f6789984-0e03-4dcd-bb2d-4f65ba1bcf10

**Fire · What is still missing after revision?** · [Full video at 04:16](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=256)

The flames on the left and right now line up more closely. A gap remains in the center. The second half shows how V4 distinguishes starting a new effect from taking over an existing project.

https://github.com/user-attachments/assets/3bcc0ea7-f6e5-4788-86c5-cb7c73186115

Early comparisons · [Water lotus and UE playback](https://www.bilibili.com/video/BV1FCCszAE4e/) ([original reference by Jie_v22](https://www.bilibili.com/video/BV1jM1qzaEsV/)) · [After adding project standards](https://www.bilibili.com/video/BV1TRywzJESH/)

</details>

<details>
<summary><strong>Concept to Niagara · From four panels to three launches</strong></summary>

**Handoff v1.6 · Space and timing** · [Full video at 05:19](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=319)

The drawing gives the launch order. The team chose a 16-frame interval and checked occlusion and trail paths from the side.

https://github.com/user-attachments/assets/2f17b6f3-5dc2-48a5-8a37-fd387f88dc86

**Finding the second fireball on the timeline** · [Full video at 08:33](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=513)

The launches occur on frames 56, 72 and 88. The video uses a diagram to locate the second fireball. It does not show playback after a live parameter change.

https://github.com/user-attachments/assets/80edc515-3785-4dc3-8846-e1329064a1e4

</details>

<details>
<summary><strong>Guiyue materials · Breaking down the trail</strong></summary>

**Guiyue Free** · [Full video at 07:09](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=429)

Trace the flame core, outer flame, flash and trail back to their textures and material parameters. The index contains no Guiyue material assets.

https://github.com/user-attachments/assets/8efc8f60-ab22-4c46-9eee-94ca83cad553

</details>

<details>
<summary><strong>Release trailer · 52 seconds</strong></summary>

**Water lotus, magic circle and Triple Fireball**

A quick look at version comparisons, concept art, material instances and Niagara curves. Filmed before the public release.

https://github.com/user-attachments/assets/5a250b94-be6d-40d1-9788-8a8abe26baf4

Thanks to Guiyue (归玥) for the material architecture and 八一丨BAYI for VFX guidance. Third-party assets shown in the demos remain subject to their respective licenses.

</details>

**UE 5.9 compatibility** · The team used Unreal VFX v4.1.0 on UE 5.9.0 (CL 61469031) to create Niagara effects, arrange a shot in Sequencer and review the final render. This record covers the original version. Check the tools and parameters available in your editor before use. See the [Niagara parameter migration table](Unreal-VFX-skill/skills/unreal-vfx/references/ue-compatibility.md#niagara).

## Download and install

[All English packages, source archives and release notes](RELEASES.md)

| Skill | English ZIP | English source |
| --- | --- | --- |
| Unreal VFX · Match reference videos and check project changes | [v4.1.1](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/Unreal-VFX-skill/releases/unreal-vfx-v4.1.1-en.zip) | [Browse files](Unreal-VFX-skill/skills/unreal-vfx/) |
| Handoff · Plan Niagara motion from concept art | [v1.6](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/vfx-concept-to-niagara/releases/vfx-concept-to-niagara-v1.6-en.zip) | [Browse files](vfx-concept-to-niagara/skills/vfx-concept-to-niagara/) |
| Guiyue Free · Look up free material parameters | [For materials v5.7.2](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/guiyue-free/releases/guiyue-free-en.zip) | [Browse files](guiyue-free/skills/guiyue-free/) |

The English packages translate the documentation and prompts. The original Python scripts are unchanged, so some diagnostics remain in Chinese. Guiyue parameter names keep the spelling used in the editor.

Download the package you need. Extract it and place the folder containing `SKILL.md` in `$HOME/.agents/skills/`. Start a new conversation. Each Skill can be installed independently. The English and Chinese versions use the same Skill names. Install one version of each at a time and back up the old folder outside the skills directory before switching.

[English Unreal VFX v4.1.0](https://github.com/DaxingVFX/UE-VFX-Skill/raw/refs/heads/main/en/Unreal-VFX-skill/releases/unreal-vfx-v4.1.0-en.zip) · [Original v4.1.1 release](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v4.1.1) · [Original launch packages](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

Back up your UE project first. Confirm which assets and directories may be changed before running the tools.

## Co-authors

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

All three authors took part in design discussions, development and iteration for each Skill. They contributed equally and are credited in no particular order. The team's original work is jointly credited to all three, with no division of individual ownership by project, version or file.

## The three Skills

| Project | Invocation | Purpose |
| --- | --- | --- |
| [Unreal VFX](Unreal-VFX-skill/README.md) | `$unreal-vfx` | Analyze reference footage, build Niagara effects, arrange shots and review project changes and the final render. |
| [Handoff](vfx-concept-to-niagara/README.md) | `$vfx-concept-to-niagara` | Break concept art and storyboards down into spatial layers, timing and material changes. Distinguish what is visible from what is inferred. |
| [Guiyue Free](guiyue-free/README.md) | `$guiyue-free` | Look up switches, parameters and dynamic channels in the free Guiyue v5.7.2 parent materials. |

[Contributions and development](CONTRIBUTORS.md) · [Code reviewers](../.github/CODEOWNERS) · [Unreal VFX changelog](Unreal-VFX-skill/CHANGELOG.md) · [Handoff changelog](vfx-concept-to-niagara/CHANGELOG.md)

## Development and sources

The team used AI to help write code, organize material, design tests and review changes. The team is responsible for technical decisions, verifying results and reviewing releases.

- Some Unreal VFX resources and tools draw on or reuse material from [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill), `UE-VFX-Production01_v1` and `game-vfx`. Third-party content retains its original credits and applicable licenses.
- Guiyue Free provides a parameter index and usage notes. It contains no Guiyue material assets or paid content.

## License and scope

Original code and documentation jointly credited to Alex_yu, DaxingVFX and moyksk001 are licensed under the [MIT License](../LICENSE) in the repository root. Keep the copyright notice and the full license text when using, modifying or distributing this material.

Third-party code, documents, courses and assets belong to their respective rights holders and are subject to their own terms. The root MIT License grants no additional rights to third-party content. See the [contribution statement](CONTRIBUTORS.md) and [third-party notices](Unreal-VFX-skill/skills/unreal-vfx/THIRD_PARTY_NOTICES.en.txt).

### Additional source information

The team confirms that it wrote the nine reference documents shared by Unreal VFX and `game-vfx` and obtained redistribution permission for `inspect_channels.py`, `uv_arc.py` and `find_textures.py`. This clarification supersedes the earlier notes retained in the original package. Permission to redistribute those scripts does not authorize the team to relicense them under MIT.
