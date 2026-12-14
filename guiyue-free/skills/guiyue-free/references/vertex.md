# 08 VertexOffset · 顶点偏移与局部形变（WPO）

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 顶点偏移与空间 | `Vertex Offset ON`、`World Space`、`Dynamic ON of Offset` | 标量 `Offset Intensity` |
| 分轴强度 | `Offset XYZ ON` | 向量 `Offset XYZ Intensity` |
| 位移贴图 | `Invert ON of Offset` | 贴图 `OffsetTex`。通道 `OffsetTex Channel` |
| 位移图 UV | `Clamp U of Offset`、`Clamp V of Offset`、`Polar to VertexOffset` | 标量 `Shear U of Offset`、`Shear V of Offset`、`Polar Rotation of VertexOffset`。向量 `UV Control of OffsetTex`、`UV Offset of OffsetTex` |
| 形变区域遮罩 | `Mask ON of Offset`、`Invert ON of Offset Mask` | 贴图 `Mask of Offset`。通道 `Mask Channel of Offset`。标量 `Mask Intensity of Offset Mask`、`Mask Power of Offset Mask` |
| 形变遮罩 UV | `Clamp U of Offset Mask`、`Clamp V of Offset Mask`、`Polar to Offset Mask` | 标量 `Shear U of OffsetMask`、`Shear V of OffsetMask`、`Polar Rotation of Offset Mask`。向量 `UV Control of Offset Mask`、`UV Offset of Offset Mask` |

普通顶点偏移强度的动态开关为 `Dynamic ON of Offset`，对应 [2.Z](dynamic.md)。`UV Offset of OffsetTex` 控制位移贴图的取样坐标。
