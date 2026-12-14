# Niagara 动态通道 · 免费版 v5.7.2

编号从 0 开始。按免费母材质的 ParameterIndex、分量和开关接线查找。表中列出动态分支需要核对的开关。

| 通道 | 功能 | 动态输出名 | 相关开关 |
|---|---|---|---|
| `0.X` | 主图 U 偏移 | `U Offset MainTex` | `Dynamic ON` 开 |
| `0.Y` | 主图 V 偏移 | `V Offset MainTex` | `Dynamic ON` 开 |
| `0.Z` | 主遮罩 U 偏移 | `U Offset MaskTex` | `Mask ON` 开、`Dynamic ON of Mask` 开 |
| `0.W` | 主遮罩 V 偏移 | `V Offset MaskTex` | `Mask ON` 开、`Dynamic ON of Mask` 开 |
| `1.X` | 普通噪波强度 | `Noise Intensity` | `Noise ON` 开、`Flowmap ON` 关、`Dynamic ON of Noise` 开 |
| `1.Y` | 流向图强度 | `Flowmap Intensity` | `Noise ON` 开、`Flowmap ON` 开、`Dynamic ON of Noise` 开 |
| `1.Z` | 普通溶解强度 | `Dissolve Intensity` | `Dissolve ON` 开、`Dynamic ON of Dissolve` 开 |
| `1.W` | 定向溶解强度 | `Dissolve Ramp Intensity` | `Dissolve Ramp ON` 开、`Dynamic ON of Dissolve Ramp` 开 |
| `2.X` | 折射强度 | `Refraction Intensity` | `Refraction ON` 开、`Dynamic ON of Refraction` 开 |
| `2.Y` | 视差强度 | `Parallax Intensity` | `Parallax ON` 开、`Dynamic ON of Parallax` 开 |
| `2.Z` | 顶点偏移强度 | `VertexOffset Intensity` | `Vertex Offset ON` 开、`Dynamic ON of Offset` 开 |
| `2.W` | 定向颜色渐变强度 | `Ramp to UV Intensity` | `Ramp to UV ON` 开、`Dynamic ON of Ramp Color Intensity` 开 |
| `3.X` | 溶解图 U 偏移 | `Dissolve U Offset` | `Dissolve ON` 开、`Dynamic ON of Dissolve Offset` 开 |
| `3.Y` | 溶解图 V 偏移 | `Dissolve V Offset` | `Dissolve ON` 开、`Dynamic ON of Dissolve Offset` 开 |
| `3.Z` | 未分配 | `None` | — |
| `3.W` | 非循环序列进度 | `Sequence` | `Sub UV Model ON` 开、`Non Loop` 开、`Dynamic of Sub UV` 开 |

第 0 组四个原始输出标签的末尾各有一个空格。表中按显示文字列出，绑定以组号和分量为准。

主图、主遮罩和溶解图的动态偏移与对应的静态偏移相加。`1.W` 接定向溶解，`2.Z` 接顶点偏移，`3.W` 接非循环序列进度。不得用 `3.Z` 驱动色相分离。
