# 01 MainTex · 主贴图、序列图与法线

| 功能 | 开关 | 参数原名 |
|---|---|---|
| 主图颜色与强度 | `Back Color ON` | 标量 `Color Intensity`、`Desaturation`。向量 `Main Color`、`Back Color` |
| 普通主图与通道 | — | 贴图 `MainTex`。通道 `RGB Channel`、`MainTex Channel`。向量 `RGB Refine Control of MainTex`、`Alpha Refine Control of MainTex` |
| 主图平铺、速度、偏移 | `Dynamic ON` | 向量 `UV Control`、`UV Offset` |
| 限制、切变与极坐标 | `Clamp U`、`Clamp V`、`Polar ON` | 标量 `Shear U`、`Shear V`、`Polar Rotation` |
| 序列图取样 | `Sub UV Model ON` | 纹理对象 `MainTex Sub UV`。通道 `Channel of Sub UV`。标量 `U Tiling of SubUV`、`V Tiling of SubUV` |
| 序列播放与指定静帧 | `Non Loop`、`Play Back`、`Dynamic of Sub UV` | 标量 `Static` |
| 顶点色与骨骼网格 | `VertexColor ON`、`Skeleton Mesh ON` | — |
| 基础色与表面属性 | `BaseColorTex ON` | 贴图 `BaseColorTex`。向量 `Base Color`、`MSR` |
| 基础色 UV | `Clamp U of BaseColor`、`Clamp V of BaseColor`、`Polar ON of BaseColor` | 标量 `Shear U of BaseColor`、`Shear V of BaseColor`、`Polar Rotation of BaseColor`。向量 `UV Control of BaseColor`、`UV Offset of BaseColor` |
| 法线图 | `Normal ON` | 贴图 `NormalTex`。标量 `Normal Intensity` |
| 法线 UV | `Clamp U ofNormal`、`Clamp V ofNormal`、`Polar ON ofNormal` | 标量 `Shear U ofNormal`、`Shear V ofNormal`、`Polar Rotation of Normal`。向量 `UV Control ofNormal`、`UV Offset ofNormal` |
| 法线跟随主图、基础色或折射 UV | `MainTex/Self   UVFollow`、`BaseColor/Self   UVFollow`、`Refraction/Self   UVFollow` | — |

普通主图用 `MainTex`。开启 `Sub UV Model ON` 后查 `MainTex Sub UV`。序列速度 `Play Speed` 在 [02 Color Control](color.md)，动态序列进度在 [3.W](dynamic.md)。

三个 `UVFollow` 名称中的 `Self` 与 `UVFollow` 之间各有三个空格。
