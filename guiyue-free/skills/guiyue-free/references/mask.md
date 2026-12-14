# 03 Mask · 主遮罩与第二遮罩

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 主遮罩 | `Mask ON`、`Invert ON of Mask` | 贴图 `Mask`。通道 `Mask Channel`。标量 `Mask Intensity`、`Mask Power` |
| 主遮罩坐标 | `Mask UV2`、`Dynamic ON of Mask` | 向量 `UV Control of Mask`、`UV Offset of Mask` |
| 主遮罩边界与极坐标 | `Clamp U of Mask`、`Clamp V of Mask`、`Polar to Mask` | 标量 `Shear U of Mask`、`Shear V of Mask`、`Polar Rotation of Mask` |
| 第二遮罩 | `Mask2 ON`、`Invert ON of Mask2` | 贴图 `_Mask2`。通道 `_Mask2 Channel`。标量 `_Mask2 Intensity`、`_Mask2 Power` |
| 第二遮罩坐标 | — | 向量 `_UV Control of Mask2`、`_UV Offset of Mask2` |
| 第二遮罩边界与极坐标 | `Clamp U of Mask2`、`Clamp V of Mask2`、`Polar to Mask2` | 标量 `Shear U of Mask2`、`Shear V of Mask2`、`Polar Rotation of Mask2` |

`Mask UV2` 选择主遮罩的第二套 UV。增加第二张遮罩查 `Mask2 ON`。第二遮罩的贴图、通道、强度和 UV 名称带前导下划线。
