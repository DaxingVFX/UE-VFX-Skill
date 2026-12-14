# 07 Fresnel · 菲尼尔边缘光与透明度

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 透明度菲尼尔 | `Alpha Fresnel ON`、`Fresnel Invert of Alpha` | 标量 `Power_Fresnel`、`Wipe Intensity of Alpha Fresnel`、`Power Invert_Fresnel` |
| 叠加边缘光 | `Add Fresnel ON`、`Fresnel Invert of Add` | 标量 `Color Intensity of Fresnel`、`Power_Add Fresnel`、`Wipe Intensity of Add Fresnel`、`Power Invert_Add Fresnel`。向量 `Fresnel Color` |
| 菲尼尔贴图 | `FresnelTex ON`、`Invert ON of Fresnel` | 贴图 `FresnelTex`。通道 `FresnelTex Channel` |
| 菲尼尔贴图 UV | `Clamp U of Fresnel`、`Clamp V of Fresnel`、`Polar to Fresnel` | 标量 `Shear U of Fresnel`、`Shear V of Fresnel`、`Polar Rotation of Fresnel`。向量 `UV Control of Fresnel`、`UV Offset of Fresnel` |
| 菲尼尔遮罩 | `Mask ON of Fresnel`、`Invert ON of Fresnel Mask` | 贴图 `Mask of Fresnel Mask`。通道 `Mask Channel of Fresnel Mask`。标量 `Mask Intensity of Fresnel Mask`、`Mask Power of Fresnel Mask` |
| 菲尼尔遮罩 UV | `Clamp U of Fresnel Mask`、`Clamp V of Fresnel Mask`、`Polar to Fresnel Mask` | 标量 `Shear U of FresnelMask`、`Shear V of FresnelMask`、`Polar Rotation of Fresnel Mask`。向量 `UV Control of Fresnel Mask`、`UV Offset of Fresnel Mask` |

叠加边光的亮度查 `Color Intensity of Fresnel`，边缘分布查 `Power_Add Fresnel`。
