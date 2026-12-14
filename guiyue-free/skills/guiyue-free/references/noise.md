# 04 Noise · 噪波扭曲与流向图

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 普通噪波 | `Noise ON`、`Invert ON of Noise` | 贴图 `NoiseTex`。通道 `NoiseTex Channel`。标量 `Noise Intensity` |
| 改用法线采样 | `Normal Sample ON of Noise` | 贴图 `Normal NoiseTex` |
| 流向图 | `Flowmap ON` | 贴图 `Flowmap`。标量 `Flowmap Intensity` |
| 强度的动态输入 | `Dynamic ON of Noise` | — |
| 噪波 UV | `Clamp U of Noise`、`Clamp V of Noise`、`Polar to Noise` | 标量 `Shear U of Noise`、`Shear V of Noise`、`Polar Rotation of Noise`。向量 `UV Control of Noise`、`UV Offset of Noise` |
| 扭曲区域遮罩 | `Mask ON of Noise`、`Invert ON of Noise Mask` | 贴图 `Mask of Noise`。通道 `Mask Channel of Noise`。标量 `Mask Intensity of Noise`、`Mask Power of Noise` |
| 扭曲遮罩 UV | `Clamp U of Noise Mask`、`Clamp V of Noise Mask`、`Polar to Noise Mask` | 标量 `Shear U of NoiseMask`、`Shear V of NoiseMask`、`Polar Rotation of Noise Mask`。向量 `UV Control of Noise Mask`、`UV Offset of Noise Mask` |
| 对主图、遮罩与溶解的权重 | — | 标量 `Noise to MainTex`、`Noise to Mask`、`Noise to Mask2`、`Noise to Dissolve`、`Noise to UV Dissolve` |
| 对叠图、折射、渐变与基础色的权重 | — | 标量 `Noise to AddTex`、`Noise to Refraction`、`Noise to Refraction Mask`、`Noise to Ramp`、`Noise to BaseColor` |

`Noise ON` 开启后，`Flowmap ON` 关闭时查普通噪波，开启时查流向图。普通噪波的 `Normal Sample ON of Noise` 关闭时取 `NoiseTex`，开启时取 `Normal NoiseTex`。

`Noise Intensity` 与 `Flowmap Intensity` 分别对应 [1.X 与 1.Y](dynamic.md)。查受影响的目标时，主图看 `Noise to MainTex`，溶解看 `Noise to Dissolve`。背景折射另查 [06 Refraction](refraction.md)。
