---
name: guiyue-free
description: 归玥免费版 v5.7.2 材质参数索引。UE 特效制作、game-vfx、unreal-vfx 或 Handoff 核实本机未找到归玥付费版时，按功能查 MM_归玥5_7_2 的材质实例开关、参数原名和 Niagara 动态通道。已找到付费版时不自动切换。
---

# 归玥免费版 · 材质参数索引

制作时仅在确认本机未找到归玥付费版后使用本索引。沿用原 Skill 的检查范围，核对工程和已知本机材质库。找到有效的付费版母材质（如 LTS 的 Pro 或 Simple）就返回原流程。仅工程未导入、尚未核查或目录不可访问时，不得判定本机缺少付费版。零字节文件不算有效资产。

以下名称只对应免费版 `MM_归玥5_7_2`。使用前必须核对实际父级。免费版也未找到时，标明缺少该母材质并返回原 Skill。不得把索引或压缩包当作已载入的资产。禁止套用付费版的通道表。

## 按用途查询

- 已知付费版中文参数名时查[常用名称对照](references/lts-names.md)。
- 要从 Niagara 驱动材质时查[动态开关与通道](references/dynamic.md)。
- 只查一个功能时打开下表对应的模块。表内开关按实际分支取用，不得整列全开。

| 免费版分组 | 功能 | 首查名称 |
|---|---|---|
| [01 MainTex](references/main.md) | 主贴图、序列图与法线 | 主图 `MainTex`，序列图 `Sub UV Model ON`，背面色 `Back Color ON` |
| [02 Color Control](references/color.md) | 颜色、叠图与渐变 | `Color Control ON`、`AddTex ON`、`Ramp to Color ON` |
| [03 Mask](references/mask.md) | 主遮罩与第二遮罩 | `Mask ON`、`Mask2 ON` |
| [04 Noise](references/noise.md) | 噪波扭曲与流向图 | `Noise ON`、`Flowmap ON`、`Noise to MainTex` |
| [05 Dissolve](references/dissolve.md) | 溶解、软边与定向溶解 | `Dissolve ON`、`Dissolve Ramp ON` |
| [06 Refraction](references/refraction.md) | 折射与折射遮罩 | `Refraction ON`、`RefractionTex ON` |
| [07 Fresnel](references/fresnel.md) | 菲尼尔边缘光与透明度 | `Add Fresnel ON`、`Alpha Fresnel ON` |
| [08 VertexOffset](references/vertex.md) | 顶点偏移与局部形变（WPO） | `Vertex Offset ON`、`OffsetTex`、`Mask ON of Offset` |
| [09 Parallax](references/other.md) | 视差映射 | `Parallax ON` |
| [10 Mirror Face](references/other.md) | 镜面反射 | `Mirror Face ON` |
| [11 Soft Particle](references/other.md) | 软粒子 | `Soft Particle ON` |
| [12 Lambert Shadow](references/other.md) | 明暗交界与阴影 | `Lambert ON` |
| [13 ZTop](references/other.md) | 置顶显示 | `ZTop` |

## 向量分量速查

| 参数 | R | G | B | A |
|---|---|---|---|---|
| `UV Control` 系列 | `U Tiling` | `V Tiling` | `U Speed` | `V Speed` |
| `UV Offset` 系列 | `U Offset` | `V Offset` | `Rotation` | `Centre Scale` |
| 各组 `Refine Control` | `_Power` | `_HDR Intensity` | `_Soft HDR Intensity` | `_Lerp Intensity` |
| `Ramp to UV Axis`、`Dissolve Ramp Axis`、`Offset XYZ Intensity` | `X Axis` | `Y Axis` | `Z Axis` | — |
| `MSR` | `金属度` | `高光度` | `粗糙度` | — |
| `Ramp to Color Control` | `Alpha Power` | `Alpha Intensity` | `Lerp Shift` | `Rotation` |
| `Mirror Rotation` | `Rotation A` | `Rotation B` | `Rotation C` | — |

名称取自 `Content/归玥材质v5_7/MM_归玥5_7_2.uasset` 的参数节点。不同分支的同名节点合并列出。
