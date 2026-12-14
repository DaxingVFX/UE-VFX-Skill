# ArtSkill · UE 特效美术设计与制作决策

`$ue-vfx-art-direction` 用于分析特效课程、原画和录像，规划视觉分层与运动节奏，核对材质实例的可调范围，并按画面证据评审成片。

[技能入口](skills/ue-vfx-art-direction/SKILL.md) · [调用配置](skills/ue-vfx-art-direction/agents/openai.yaml)

[下载 ArtSkill 安装包与源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14)

## 安装

复制完整的 `skills/ue-vfx-art-direction/`，或解压 `ue-vfx-art-direction.zip`。安装后入口为 `$HOME/.agents/skills/ue-vfx-art-direction/SKILL.md`。原包未标注版本号。

## 使用

> 使用 $ue-vfx-art-direction 分析这段特效。指出第一眼的视觉重心、力量传递方向和消散时机，列出各层的作用与可调参数。只给方案，不操作工程。

| 任务 | 参考 | 主要内容 |
| --- | --- | --- |
| 课程与画面拆解 | [美术原理](skills/ue-vfx-art-direction/references/art-principles.md) | 色彩与明度、形态与扭曲、节奏与多层对时 |
| 刀光与弧形拖尾 | [刀光案例](skills/ue-vfx-art-direction/references/slash.md) | 五个主层、两个可选层及 0.30 秒示范节奏 |
| 指定母材质 | [材质实例](skills/ue-vfx-art-direction/references/materials.md) | 核查渲染绑定、材质分支、参数来源与可改范围 |
| 画面评审 | [评审与权重](skills/ue-vfx-art-direction/references/review.md) | 刀光专项与通用成品两套评分表、证据缺口和返修复验 |
| 分数汇总 | [评分脚本](skills/ue-vfx-art-direction/scripts/review.py) | 按已给分数和对应权重求和，列出未评项目 |

## 量化评审

需要量化时，在技能目录下使用 Python 3 运行评分脚本。按所选评分表的顺序输入 0 至 10 分，缺少证据的项目用 `?` 占位。脚本仅计算权重与得分，不读取视频或连接 UE。

```text
python scripts/review.py slash 8 9 7 6 8
python scripts/review.py slash 8 "?" 7 "?" "?"
python scripts/review.py general 8 9 7 8 9 8
```

刀光示例的完整得分为 77.5/100。仅能核对轮廓和色彩时，已评部分为 38/50，其余三项待核实。

## 内容来源与适用范围

本项目沿用 UE 特效 Skill 合集的共同署名。我们参考网络特效教学视频、公开技术资料和美术案例，整理了适用于 Unreal Engine 实时特效的美术判断、制作方法和评审标准。

[美术原理](skills/ue-vfx-art-direction/references/art-principles.md) 保留了第 08–10 课的观察记录、时间码和补充参考资料。三节课的课程名称、讲师及原始链接尚待核实。

本子目录部分内容来源待核实，在核实前不纳入根目录 MIT 许可证的覆盖范围。

原课程与教学内容的权利归各自权利人所有。本包不含原始课程视频、音频、截图、字幕文件、模型权重或配套工程资产。
