# Astra 14.2 中文双技能预览版

> **已知限制 · 自由视角**　主镜头的效果不能代表自由视角。已有多视图记录也无法保证侧视、俯视时的轮廓和层次完整。请在 UE 中暂停到峰值和交接帧，绕主体查看侧面、背面和上方，再从这些角度播放一遍，人工检查薄片、穿插、遮挡与突然消失。

想把一张水刃手稿变成动作，先用 Handoff 拆解挥刀、停刀和水滴离体的时机。要在 UE 中做出来，再用 Unreal VFX 检查每层运动、材质与镜头。两项技能可以单独安装。

| 要做的事 | 下载并解压 | 新对话里核对的版本 |
| --- | --- | --- |
| 从原画或分镜推演动作 | `vfx-concept-to-niagara-astra14.2-preview.zip` | `1.6+astra.14.2` |
| 制作 Niagara 特效或返修镜头 | `unreal-vfx-astra14.2-preview.zip` | `4.1.0+astra.14.2.review.1` |
| 审查两个技能的来源、实现及测试 | `ue-vfx-skill-astra14.2-zh-source.zip` | 包含表中两个版本 |

制作端沿用审阅版标识，已保留 v4.1.1 的批次校验。已有工序请在原版完成或封存。工序记录与写入授权不能跨版本沿用，换版后请重新确认目标、保护项与写入范围。

## 安装与回退

1. 从同一版本取得 `SHA256SUMS.txt`，将下载件的 SHA-256 与**同名文件**所在行比对，字母大小写可忽略。Windows 在下载目录打开 PowerShell，运行 `Get-FileHash -Algorithm SHA256 -LiteralPath .\unreal-vfx-astra14.2-preview.zip`，检查其他文件时替换文件名。
2. 先在临时目录解压。若已安装同名技能，将旧目录整体移到技能搜索路径之外备份。请勿把新版覆盖到旧版目录上。
3. 对使用 `$HOME/.agents/skills/` 的宿主，把内含 `SKILL.md` 的整个技能目录复制进去。Windows 的 `$HOME` 为 PowerShell 用户主目录。不要多套一层 ZIP 文件名。
4. 新建对话，明确调用技能，先核对名称、路径及 `SKILL.md` 中的版本。若仍读到旧版，检查其他技能搜索路径中是否存在同名副本。回退时先移走预览版，整体恢复备份，重新打开对话。

```text
$HOME/.agents/skills/unreal-vfx/SKILL.md
$HOME/.agents/skills/vfx-concept-to-niagara/SKILL.md
```

从源码安装时，只复制 `Unreal-VFX-skill/skills/unreal-vfx/` 和 `vfx-concept-to-niagara/skills/vfx-concept-to-niagara/` 中需要的目录。源码根目录的 `ASTRA-REVIEW.md` 还提供返修示例、离线测试及重建命令。

## 第一次试用

> 用 $vfx-concept-to-niagara 拆解这张水刃手稿。哪些轮廓能直接看见？哪些动作需要推演？给两种停刀后水滴的去向和判断方法。只看附件，不动工程。

> 用 $unreal-vfx 对照这两段预览。定位第一处错位的时间，说明如何区分纹样在流动和遮罩在揭开。只分析附件，不操作编辑器。

只讨论时保持只读。后续可以明确委托制作，写清目标工程、允许改动的资产、必须保留的部分与交付要求。自动发现技能不授予写入权限。制作前备份工程，核对 UE 版本、可用的编辑器接口和资产许可。

这些技能依赖宿主提供操作能力。工序工具使用 Python 3，离线测试使用 Python 3.12 和 Pillow。部分图像工具需要 Pillow，读取视频时间戳及整镜验收需要本机可调用的 ffprobe。安装包不含 UE、编辑器插件、商业材质、示例工程或视频。使用归玥时应核实工程内已获授权的父材质和版本。

## 共同署名与来源

Alex_yu、DaxingVFX、moyksk001 共同署名，贡献均等，署名不分先后。团队原创部分按 MIT 授权，许可全文见各安装目录的 `LICENSE-MIT.txt` 和源码根目录 `LICENSE`。团队使用 AI 辅助开发与审查。

Unreal VFX 部分内容源自或参考 [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill)、`UE-VFX-Production01_v1` 和 `game-vfx`。请保留制作端的 `LICENSE` 与 `THIRD_PARTY_NOTICES.txt`。团队已确认 `inspect_channels.py`、`uv_arc.py`、`find_textures.py` 的再分发授权，三份脚本不纳入团队 MIT。原画、录像与第三方资产适用各自的许可。ArtSkill 继续暂停提供。

[项目主页](https://github.com/DaxingVFX/UE-VFX-Skill) · [反馈与讨论](https://github.com/DaxingVFX/UE-VFX-Skill/discussions)
