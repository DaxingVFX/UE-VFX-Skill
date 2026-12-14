# 02 Color Control · 颜色、叠图与渐变

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 整体亮度、饱和度与透明度 | `Color Control ON` | 标量 `All Color Intensity`、`All Desaturation`、`All Opacity` |
| 色相 | `HueShift ON` | 标量 `Shift Intensity` |
| 叠图输入与通道 | `AddTex ON` | 贴图 `AddTex`。通道 `RGB Channel of AddTex`、`Alpha Channel of AddTex`。向量 `Color of AddTex` |
| 叠图对颜色、透明度的影响 | `To Color ofAddTex ON`、`To Alpha ofAddTex ON`、`Add of AddTex ON`、`Lerp of AddTex ON` | 标量 `Lerp Intensity of AddTexColor`、`Lerp Intensity of AddTexAlpha` |
| 叠图 UV | `AddTex Self UV`、`Clamp U of AddTex`、`Clamp V of AddTex`、`Polar ON to AddTex` | 标量 `Polar Rotation of AddTex`。向量 `UV Control of AddTex`、`UV Offset of AddTex` |
| 叠图明暗与透明度整理 | — | 向量 `RGB Refine Control of AddTex`、`Alpha Refine Control of AddTex` |
| 序列播放速度 | — | 标量 `Play Speed` |
| 像素化 | `Pixel Model ON` | 标量 `Pixel Intensity` |
| 渐变来源与映射 | `Ramp to Color ON`、`Ramp to UV ON`、`Alpha/UV of AddTex`、`Use AddTex Alpha` | 向量 `Ramp to Color Control` |
| 渐变各段颜色 | `Color ABC ON` | 向量 `Color A`、`Color B`、`Color C` |
| 定向渐变 | `Dynamic ON of Ramp Color Intensity` | 标量 `Ramp to UV Intensity`、`Ramp to UV Width Power`。向量 `Ramp to UV Axis` |

`All Opacity` 控制整体透明度。需要局部侵蚀时查 [05 Dissolve](dissolve.md)。
