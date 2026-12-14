# 06 Refraction · 折射与折射遮罩

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 折射模式与强度 | `Refraction ON`、`Only Refraction ON`、`Dynamic ON of Refraction` | 标量 `Refraction Intensity` |
| 独立折射图 | `RefractionTex ON`、`Invert ON of Refraction` | 贴图 `RefractionTex`。通道 `RefractionTex Channel` |
| 折射图 UV | `Clamp U of Refraction`、`Clamp V of Refraction`、`Polar to Refraction` | 标量 `Shear U of Refraction`、`Shear V of Refraction`、`Polar Rotation of Refraction`。向量 `UV Control of RefractionTex`、`UV Offset of Refraction` |
| 折射遮罩 | `Mask ON of Refraction`、`Invert ON of Refraction Mask` | 贴图 `Mask of Refraction`。通道 `Mask Channel of Refraction`。标量 `Mask Intensity of Refraction`、`Mask Power of Refraction` |
| 折射遮罩 UV | `Clamp U of Refraction Mask`、`Clamp V of Refraction Mask`、`Polar to Refraction Mask` | 标量 `Shear U of RefractionMsk`、`Shear V of RefractionMask`、`Polar Rotation of Refraction Mask`。向量 `UV Control of Refraction Mask`、`UV Offset of Refraction Mask` |

`Only Refraction ON` 只保留折射。折射遮罩 U 切变的原名是 `Shear U of RefractionMsk`，V 切变为 `Shear V of RefractionMask`。
