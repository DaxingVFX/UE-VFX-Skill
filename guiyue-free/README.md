# 归玥免费版材质参数索引

`$guiyue-free` 收录归玥免费版 **v5.7.2** 母材质 `MM_归玥5_7_2` 的开关、参数原名、向量分量与 Niagara 动态通道。版本号指目标材质版本。索引仅含 Markdown，不含材质资产。

[完整索引](skills/guiyue-free/SKILL.md) · [LTS 名称对照](skills/guiyue-free/references/lts-names.md) · [Niagara 动态通道](skills/guiyue-free/references/dynamic.md)

## 共同作者

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三位作者共同参与本项目的设计讨论、开发与迭代，贡献均等，署名不分先后。团队使用 AI 辅助开发与审查，技术决策和发布审核由团队负责。

[下载 Guiyue Free 安装包与源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## 安装与触发

从源码复制完整的 `skills/guiyue-free/`，或解压 `guiyue-free.zip`。安装后入口为 `$HOME/.agents/skills/guiyue-free/SKILL.md`，与主 Skill 并列。

1. 先核查工程与已知本机材质库。存在有效的付费版父级时沿用主 Skill 的原流程。
2. 仅在确认本机未找到付费版，且实际父级为 `MM_归玥5_7_2` 时使用下表。工程尚未导入、目录无法访问或未完成检查均不足以判定缺少付费版。
3. 按使用分支核对开关、通道及分量。缺少免费版父级时记录缺口并返回主流程。

## 功能分组

| 编号 | 模块 |
| --- | --- |
| 01 | [主贴图、序列与法线](skills/guiyue-free/references/main.md) |
| 02 | [颜色、叠图与渐变](skills/guiyue-free/references/color.md) |
| 03 | [主遮罩与第二遮罩](skills/guiyue-free/references/mask.md) |
| 04 | [噪波与流向图](skills/guiyue-free/references/noise.md) |
| 05 | [溶解、软边与定向溶解](skills/guiyue-free/references/dissolve.md) |
| 06 | [折射与折射遮罩](skills/guiyue-free/references/refraction.md) |
| 07 | [菲尼尔](skills/guiyue-free/references/fresnel.md) |
| 08 | [顶点偏移](skills/guiyue-free/references/vertex.md) |
| 09–13 | [视差、镜面、软粒子、明暗交界与置顶](skills/guiyue-free/references/other.md) |

## 索引与材质资产

本项目的共同署名涵盖团队编写的参数索引和使用说明。归玥材质包、着色器、贴图、模型、工程资产及相关品牌的权利归各自权利人所有。索引不包含原始材质资产或付费内容，也不授予使用、复制或再分发第三方资产的权利。
