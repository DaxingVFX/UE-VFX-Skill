# Handoff 技术变更记录

## Astra 14.2 中文双技能预览版

- 从原画与视频中分开记录可见事实和动作推演。按受力、破碎、离体和余势分层，写清每层的验证方法。
- 针对同一视觉目标比较载体和渲染方法。选定做法后，拆开材质输入、运动来源和组合贡献，检查主形与要保留的细节。
- 技能正文与历史 `1.6+astra.14.2` 一致。工程操作仍需明确委托。

## v1.2 → v1.6

| 模块 | v1.2 文件数 | v1.6 文件数 | 新增 | 修改 | 删除 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 入口与调用配置 | 2 | 2 | 0 | 2 | 0 |
| 专项资料 | 5 | 15 | 10 | 5 | 0 |
| 合计 | 7 | 17 | 10 | 7 | 0 |

按 `vfx-concept-to-niagara` 两个原始安装包的相对路径和文件内容对比。所有变更均为两个版本之间的净差异。

## 入口与分工

- [SKILL.md](skills/vfx-concept-to-niagara/SKILL.md) 保留完整读图、动作推演、三维结构、节奏、贴图材质和 Niagara 分层流程。v1.6 增加按美术问题选读的索引，单列渲染器选型与材质动态造型。
- 评审从最影响辨识度或力度的一处偏差开始，记录画面依据、保护项和复验条件。与 `game-vfx` 协作时，结构修改与资产写入按工程流程执行。
- [agents/openai.yaml](skills/vfx-concept-to-niagara/agents/openai.yaml) 更新简述和默认提示。输入包含实机画面时增加首要偏差与复验方法，默认保持工程只读。

## 新增专项资料

| 文件 | 新增内容 |
| --- | --- |
| [visual-hierarchy.md](skills/vfx-concept-to-niagara/references/visual-hierarchy.md) | 按观看距离和动作阶段确定主形、负空间、视线转移与系列特征。 |
| [color-value.md](skills/vfx-concept-to-niagara/references/color-value.md) | 对照相邻色块的明度、面积、饱和度与持续时长。用灰度、彩色和辉光前后的画面区分遮挡、过亮和色相丢失。 |
| [combat-readability.md](skills/vfx-concept-to-niagara/references/combat-readability.md) | 定位同屏重叠、机位及画质变化下首次发生的来源、方向、范围或时机误读。 |
| [timing-design.md](skills/vfx-concept-to-niagara/references/timing-design.md) | 分开影片时间、事件时间与粒子年龄。对照速度、角速度、尺寸、亮度和显隐的峰值次序、曲线中段与动作交接。 |
| [renderers.md](skills/vfx-concept-to-niagara/references/renderers.md) | 区分独立粒子与共享模拟的多次绘制。补充 Sprite 朝向、Mesh 复用、材质逐槽覆盖、意外回退及渲染器迁移检查。 |
| [material-shaping.md](skills/vfx-concept-to-niagara/references/material-shaping.md) | 先选取可跟踪的形状和稳定区，再按受力方向设计笔触、开口、断裂与残留，将中间形态落实到贴图和运动。 |
| [material-response.md](skills/vfx-concept-to-niagara/references/material-response.md) | 从最终可见特征追溯材质父级、分支、通道与有效范围。分别判断输入未生效、变化太小及合成遮蔽。 |
| [visual-diagnosis.md](skills/vfx-concept-to-niagara/references/visual-diagnosis.md) | 从最早出现偏差的时刻选择单项对照，按观察结果区分形体、运动、材质与镜头因素。 |
| [design-comparisons.md](skills/vfx-concept-to-niagara/references/design-comparisons.md) | 按原画、分镜和动态参考区分证据，使用同一批资产比较节奏方案，保存反例和改变判断的条件。 |
| [art-review.md](skills/vfx-concept-to-niagara/references/art-review.md) | 区分原画评审、实机评审、版本比较与获准返修。对齐镜头、视距、曝光、事件和时间，分别记录改善、损失与剩余偏差。 |

## 原有专项资料修订

| 文件 | v1.2 基线 | v1.6 修订 |
| --- | --- | --- |
| [case-study.md](skills/vfx-concept-to-niagara/references/case-study.md) | 双线地面反馈、镂空球、墨弧和碎晶分件 | 按飞行、命中、蓄力、爆发和解体追踪视觉主次与保护项。补充墨弧从饱满到断裂的试作与复验顺序。 |
| [spatial-design.md](skills/vfx-concept-to-niagara/references/spatial-design.md) | 镜头、尺度、锚点、遮挡和 UV | 先划分独立运动单元，再按朝向、共享模拟与材质槽选择载体。细分平地、坡面和起伏地表的贴附条件。 |
| [textures.md](skills/vfx-concept-to-niagara/references/textures.md) | 贴图分件、通道打包、方向和导入核对 | 增加远近视距、硬软边、平铺重复和图集串格检查。用灰度阈值扫描核对薄桥断开、孔洞显露和笔尖残留的先后。 |
| [material-edges.md](skills/vfx-concept-to-niagara/references/material-edges.md) | 主纹、遮罩、扰动、溶解和动态输入 | 从最终材质槽追查专属实例与父级。分离扰动权重、纹理偏移和溶解阈值，先验证常量，再核对 Niagara 动态输入的索引、分量与写入阶段。 |
| [niagara.md](skills/vfx-concept-to-niagara/references/niagara.md) | 触发、粒龄、轨迹与独立模拟 | 将节奏决策转入多属性曲线专项。补充简化形体的单项对照、成组飞丝拆粒子的生成和停发条件，以及实际生效材质的回查。 |

## 安装兼容性

两个版本使用同一调用名 `$vfx-concept-to-niagara`，安装目录均为 `vfx-concept-to-niagara/`。v1.6 的入口引用新增专项，升级时须一起更新 `SKILL.md`、`agents/openai.yaml` 与完整的 `references/`。两个安装包均不含引擎插件、执行脚本或材质资产。
