# Handoff · 特效原画与 Niagara 动态设计

`$vfx-concept-to-niagara` 将原画、分镜与动态参考拆解为三维结构、独立运动单元、节奏、渲染载体和材质变化。本页源码为 **Astra 14.2 审阅版**。下方下载链接仍指向已发布版本。可先读[审阅版用法与复测](../ASTRA-REVIEW.md)。

[技能入口](skills/vfx-concept-to-niagara/SKILL.md) · [v1.2 → v1.6 技术变更](CHANGELOG.md)

## 共同作者

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三位作者共同参与本项目的设计讨论、开发与迭代，贡献均等，署名不分先后。团队使用 AI 辅助开发与审查，技术决策和发布审核由团队负责。

[旧版 Handoff 安装包与源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## 安装

从源码复制完整的 `skills/vfx-concept-to-niagara/`，或解压下列一个安装包。安装后入口为 `$HOME/.agents/skills/vfx-concept-to-niagara/SKILL.md`。切换版本时为旧版另存副本，避免将两个版本的资料混放。

| 安装包 | 内容 |
| --- | --- |
| `vfx-concept-to-niagara-astra14.2-preview.zip` | Astra 14.2 预览版，含入口、调用配置、15 份专项资料和团队原创许可 |
| `vfx-concept-to-niagara-v1.2.zip` | 入口、调用配置与 5 份专项资料 |
| `vfx-concept-to-niagara-v1.6.zip` | 入口、调用配置与 15 份专项资料 |

## 使用

> 使用 $vfx-concept-to-niagara 拆解这份手稿。区分画面证据与设计推演，说明每个阶段的主形、运动、载体和验证方法。先不操作工程。

| 任务 | 入口 |
| --- | --- |
| 构图和色彩 | [视觉层级](skills/vfx-concept-to-niagara/references/visual-hierarchy.md) · [明度与色彩](skills/vfx-concept-to-niagara/references/color-value.md) |
| 空间与运动 | [三维结构](skills/vfx-concept-to-niagara/references/spatial-design.md) · [节奏设计](skills/vfx-concept-to-niagara/references/timing-design.md) · [Niagara 实现](skills/vfx-concept-to-niagara/references/niagara.md) |
| 贴图与渲染 | [手绘贴图](skills/vfx-concept-to-niagara/references/textures.md) · [材质造型](skills/vfx-concept-to-niagara/references/material-shaping.md) · [渲染器与材质槽](skills/vfx-concept-to-niagara/references/renderers.md) |
| 诊断与返修 | [视觉偏差](skills/vfx-concept-to-niagara/references/visual-diagnosis.md) · [实战可读性](skills/vfx-concept-to-niagara/references/combat-readability.md) · [同条件复验](skills/vfx-concept-to-niagara/references/art-review.md) |

设计阶段区分已明确、可观察、设计推演和待验证的内容。与 `unreal-vfx` 配合时，交接画面目标、载体选择、保护项和复验条件。工程操作按实际授权范围执行。

## 参考资料与工程操作

上述共同署名适用于 Handoff 的团队原创部分。许可全文见 [LICENSE-MIT.txt](skills/vfx-concept-to-niagara/LICENSE-MIT.txt)。原画、分镜及视频参考的权利归各自权利人所有。将方案交给其他工具操作工程前，请确认目标工程、允许修改的资产及需保留的内容。
