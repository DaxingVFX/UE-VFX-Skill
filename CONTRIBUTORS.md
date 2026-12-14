# 共同署名与开发声明

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三人共同署名，贡献均等，署名不分先后。

我们共同设计和开发了这套 UE 特效 Skill。三位作者都参与了 Unreal VFX Skill（V1–V4）、Handoff（V1.2–V1.6）和 Guiyue Free 材质参数索引的设计讨论、开发与迭代。ArtSkill 沿用合集的共同署名。团队原创部分不按项目、版本或文件划分个人归属。

## 我们共同完成的工作

- 制定特效制作规范、训练框架和工程流程，把参考视频、原画和分镜转化为可在 Unreal Engine 中实现的方案。
- 设计 Niagara 特效的运动、节奏和材质表现，整理材质参数及使用条件。
- 实现自动化生产流程、工序约束和工程保护，开展版本对照实验，建立成片评审和返修方法。

## 开发与审查

我们使用 AI 辅助编写代码、整理技术资料、讨论架构、设计测试和审查改动。技术决策、结果核验与发布审核由团队负责。AI 给出的审查建议需要人工复核。

仓库通过 [CODEOWNERS](.github/CODEOWNERS) 指定代码审查人。审查、提交和仓库管理是协作职责，不改变上述共同署名。

## 归玥免费版材质参数索引

我们编写的 Guiyue Free 索引记录了免费版母材质的功能分类、参数名称、静态开关、动态参数通道和使用条件。索引不包含归玥的材质包、着色器、贴图、模型或工程资产，也不提供付费内容。归玥相关资产和品牌归各自权利人所有。本索引不授予使用、复制或再分发第三方材质资产的权利。

## ArtSkill 内容来源

我们参考网络特效教学视频、公开技术资料和美术案例，整理了适用于 Unreal Engine 实时特效的美术判断、制作方法与评审标准。原课程及教学内容的权利归各自权利人所有。ArtSkill 不包含原始视频、音频、截图、字幕文件、模型权重或配套工程资产。

[美术原理](ue-vfx-art-direction/skills/ue-vfx-art-direction/references/art-principles.md) 保留了第 08–10 课的学习记录与时间码。课程名称、讲师及原始链接尚待核实。文末列出的公开技术参考资料与这三节课的出处分开记录。

## 第三方内容

Unreal VFX Skill 的部分技术资料和工具参考或沿用了 [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill)、`UE-VFX-Production01_v1` 和 `game-vfx`。第三方内容保留原作者署名和适用的许可条款，三人共同署名仅涵盖团队的原创工作。

[上游 MIT 许可](Unreal-VFX-skill/skills/unreal-vfx/LICENSE) 和 [第三方声明](Unreal-VFX-skill/skills/unreal-vfx/THIRD_PARTY_NOTICES.txt) 的适用范围以原文为准。团队有权授权的原创部分采用[根目录 MIT 许可证](LICENSE)。[ArtSkill 中来源待核实的部分](ue-vfx-art-direction/README.md)在核实前不纳入该许可范围。共同署名不改变第三方内容的授权范围。

## 外部依赖与工程操作

不同功能可能使用 Unreal Engine、Python、Pillow、FFmpeg 或 ffprobe，相关软件遵循各自的许可条款。部分操作会创建、修改或保存工程资产，并向本地写入文件。执行前请核对目标工程、允许修改的目录、需要保护的资产和备份位置。
