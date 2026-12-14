# UE VFX Skill

一套面向 Unreal Engine Niagara 的 AI 辅助特效制作工具。可以从参考视频拆解节奏和运动，也可以从一张设计稿规划特效的形态、材质、出场和消散，再回到工程里制作与复查。

**UE 5.9 兼容性**　团队在 UE 5.9.0（CL 61469031）上用 Unreal VFX v4.1.0 完成过一次 Niagara 制作、Sequencer 编排和成片验收。使用前必须核对当前编辑器的可用工具和参数，详见 [Niagara 参数迁移表](Unreal-VFX-skill/skills/unreal-vfx/references/ue-compatibility.md#niagara)。

## 下载与安装

| Skill | 安装包 | 源码包 |
| --- | --- | --- |
| Unreal VFX · 视频复刻与工程检查 | [v4.1.1](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1-source.zip) |
| Handoff · 从设计稿规划 Niagara 动作 | [v1.6](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6-source.zip) |
| Guiyue Free · 归玥免费版参数索引 | [适用材质 v5.7.2](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free-source.zip) |
| ArtSkill · 特效美术设计与评审 | [下载](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/ue-vfx-art-direction.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/ue-vfx-art-direction-source.zip) |

首次使用请下载上表中需要的安装包，解压后把含有 `SKILL.md` 的同名目录放进 `$HOME/.agents/skills/`，然后新建对话。四个 Skill 可以单独安装。同一 Skill 的不同版本请选择其中一个，切换前请先备份旧版。

[Unreal VFX v4.1.1 更新说明](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v4.1.1) · [v4.1.1 校验清单](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/SHA256SUMS.txt)

[首发版本的 15 个安装包及 4 个源码包](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14) · [SHA-256 校验清单](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/SHA256SUMS.txt)

请先备份 UE 工程，并在运行前确认允许修改的资产和目录。

## 共同作者

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三位作者共同参与了各项 Skill 的设计讨论、开发与迭代，贡献均等，署名不分先后。团队原创部分由三人共同署名，不按项目、版本或文件划分个人归属。

## 四个 Skill

| 项目 | 调用名 | 用途 |
| --- | --- | --- |
| [Unreal VFX](Unreal-VFX-skill/README.md) | `$unreal-vfx` | 拆解参考视频，制作 Niagara 特效，编排镜头并检查工程改动与成片 |
| [Handoff](vfx-concept-to-niagara/README.md) | `$vfx-concept-to-niagara` | 把原画与分镜拆成空间层次、运动节奏和材质变化，区分画面证据与设计推演 |
| [Guiyue Free](guiyue-free/README.md) | `$guiyue-free` | 查询归玥免费版 v5.7.2 母材质的开关、参数和动态通道 |
| [ArtSkill](ue-vfx-art-direction/README.md) | `$ue-vfx-art-direction` | 评审色彩、形态和节奏，定位画面问题并提出返修建议 |

[贡献与开发声明](CONTRIBUTORS.md) · [代码审查人](.github/CODEOWNERS) · [Unreal VFX 变更记录](Unreal-VFX-skill/CHANGELOG.md) · [Handoff 变更记录](vfx-concept-to-niagara/CHANGELOG.md)

## 开发与资料来源

团队使用 AI 辅助编写代码、整理资料、设计测试和审查修改。技术决策、结果核验与发布审核由团队负责。

- Unreal VFX 的部分资料和工具参考或沿用了 [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill)、`UE-VFX-Production01_v1` 和 `game-vfx`。第三方内容保留原署名和适用的许可。
- Guiyue Free 只提供参数索引和使用说明，不包含归玥材质资产或付费内容。
- ArtSkill 参考网络教学视频、公开技术资料和美术案例整理。原课程及教学内容的权利归各自权利人所有，包内不含课程视频、音频、截图、字幕或配套工程资产。

## 许可证与适用范围

Alex_yu、DaxingVFX 和 moyksk001 共同署名的原创代码与文档按根目录 [MIT 许可证](LICENSE) 授权。使用、修改或分发这些内容时，请保留版权声明和许可全文。

- [ArtSkill](ue-vfx-art-direction/README.md) 中来源待核实的部分，包括第 08–10 课的相关学习记录，在核实前不纳入根目录 MIT 许可证的覆盖范围。
- 第三方代码、资料、课程和资产的权利归各自权利人所有，适用各自的授权条件。根目录 MIT 许可证不为第三方内容另行授权。详见[共同署名与开发声明](CONTRIBUTORS.md)和[第三方声明](Unreal-VFX-skill/skills/unreal-vfx/THIRD_PARTY_NOTICES.txt)。

### 来源补充

团队确认，Unreal VFX 中与 `game-vfx` 共有的 9 篇参考文档由团队原创，`inspect_channels.py`、`uv_arc.py` 和 `find_textures.py` 三个脚本已取得再分发授权。原包保留了核对前的说明，以上述更新为准。上述三个脚本的再分发授权不代表团队有权将其改为 MIT 许可。
