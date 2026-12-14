# 05 Dissolve · 溶解、软边与定向溶解

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 溶解图与阈值 | `Dissolve ON`、`Invert ON of Dissolve` | 贴图 `Dissolve`。通道 `Dissolve Channel`。标量 `Dissolve Intensity` |
| 边色、边宽与软硬度 | — | 标量 `Edge Width`、`Soft Edge Width`。向量 `Edge Color` |
| 溶解 UV | `Clamp U of Dissolve`、`Clamp V of Dissolve`、`Polar to Dissolve` | 标量 `Shear U of Dissolve`、`Shear V of Dissolve`、`Polar Rotation of Dissolve`。向量 `UV Control of Dissolve`、`UV Offset of Dissolve` |
| 溶解区域遮罩 | `Mask ON of Dissolve`、`Invert ON of Dissolve Mask` | 贴图 `Mask of Dissolve`。通道 `Mask Channel of Dissolve`。标量 `Mask Intensity of Dissolve Mask`、`Mask Power of Dissolve Mask` |
| 溶解遮罩 UV | `Clamp U of DissolveMask`、`Clamp V of DissolveMask`、`Polar to Dissolve Mask` | 标量 `Shear U of DissolveMask`、`Shear V of DissolveMask`、`Polar Rotation of Dissolve Mask`。向量 `UV Control of Dissolve Mask`、`UV Offset of Dissolve Mask` |
| 溶解强度与坐标的动态开关 | `Dynamic ON of Dissolve`、`Dynamic ON of Dissolve Offset` | — |
| 定向溶解 | `Dissolve Ramp ON`、`Dynamic ON of Dissolve Ramp` | 标量 `Dissolve Ramp Intensity`、`Dissolve Ramp Width Power`。向量 `Dissolve Ramp Axis` |

强度、方向和取样位置有独立输入。普通强度查 `1.Z`，定向强度查 `1.W`，溶解图偏移查 [3.X / 3.Y](dynamic.md)。`Invert ON of Dissolve` 反转溶解图，`Invert ON of Dissolve Mask` 反转溶解遮罩。
