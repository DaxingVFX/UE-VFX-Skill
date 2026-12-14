# Unreal VFX Skill

`$unreal-vfx` 用于在 Unreal Engine 中拆解参考、制作和修改 Niagara 特效，并在 Sequencer 中编排与验收镜头。当前源码为 **v4.1.0**。

[制作规范](skills/unreal-vfx/SKILL.md) · [使用说明](skills/unreal-vfx/README.md) · [v2.0.0–v4.0.1 技术变更](CHANGELOG.md)

## 共同作者

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三位作者共同参与本项目的设计讨论、开发与迭代，贡献均等，署名不分先后。团队使用 AI 辅助开发与审查，技术决策和发布审核由团队负责。

[下载 Unreal VFX 安装包与源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## 安装

从源码复制完整的 `skills/unreal-vfx/`，或解压所选版本的 `unreal-vfx-v<版本>.zip`。安装后入口为 `$HOME/.agents/skills/unreal-vfx/SKILL.md`。不同版本使用相同的调用名，切换版本时将旧版另存至技能目录以外，避免混合文件。

新建对话后，第一条消息必须明确指定 `$unreal-vfx` Skill，并要求严格遵循其中的制作流程和技术规范。不得跳过参考拆解、资产规划、制作和验收。开始制作前必须确认已加载的名称、版本与路径，完整读取相关规范。

## 模块

| 目录 | 职责 |
| --- | --- |
| [references/core/](skills/unreal-vfx/references/core/) | 节奏、层次、工序分流 |
| [references/art/](skills/unreal-vfx/references/art/) | 静态手稿的空间、动作与过渡 |
| [references/tech/](skills/unreal-vfx/references/tech/) | 主纹流动、UV 扰动与噪波控制 |
| [references/workflow/](skills/unreal-vfx/references/workflow/) | 制作、验收、游戏适配 |
| [references/](skills/unreal-vfx/references/) | 元素、动作、Niagara、材质与镜头专项 |
| [scripts/](skills/unreal-vfx/scripts/) | 工序记录、成片核验、素材检索、通道与 UV 检查、贴图处理 |

## 工具与依赖

- 制作前按 [UE 兼容性说明](skills/unreal-vfx/references/ue-compatibility.md) 核对编辑器、工程、可用工具与参数。
- 工序检查使用 Python 标准库。执行方式见 [工序检查](skills/unreal-vfx/references/workflow-gate.md)。
- `inspect_shot.py` 需要本机可调用的 `ffprobe`，`inspect_channels.py` 需要 Pillow。工具按对应任务使用。
- 归玥材质资产不随包分发。使用项目中实际存在的材质前，先核对父级、开关及输入。

## 上游声明

[原包 LICENSE](skills/unreal-vfx/LICENSE) 与 [第三方声明](skills/unreal-vfx/THIRD_PARTY_NOTICES.txt) 保留上游署名和许可范围。

共同署名适用于团队在 V1–V4 系列中的原创工作。上游内容保留原署名和许可。`UE-VFX-Production01_v1`、`game-vfx` 和 [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill) 的来源记录见[第三方声明](skills/unreal-vfx/THIRD_PARTY_NOTICES.txt)。`game-vfx` 中 `inspect_channels.py`、`uv_arc.py`、`find_textures.py` 已经团队确认取得再分发授权。与该集合同名的 9 篇参考文档由团队原创。原版源码包内保留了核对前的说明。

部分工具会写入本地文件，制作流程可能创建、修改或保存 UE 资产。执行前请确认目标工程、可修改范围和资产保护要求。
