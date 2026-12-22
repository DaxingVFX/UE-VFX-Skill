# 用 Astra 14.2 拆解和制作 Niagara 特效

> **已知限制 · 自由视角**　主镜头的效果不能代表自由视角。已有多视图记录也无法保证侧视、俯视时的轮廓和层次完整。请在 UE 中暂停到峰值和交接帧，绕主体查看侧面、背面和上方，再从这些角度播放一遍，人工检查薄片、穿插、遮挡与突然消失。

这份中文预览版从制作中常见的偏差入手。比如刀光已经从左扫到右，弧面上的纹样却一直停在原位。要判断是遮罩在揭开画面，还是纹理跟着力的方向流动，先在纹样上认准一个缺口，再看它相对弧面的位置。这个判断会直接影响下一步该改 UV、几何还是粒子。

## 从你手上的材料开始

| 我现在有 | 建议入口 | 可以直接提出的要求 |
| --- | --- | --- |
| 一张原画，动作还没定 | [原画到 Niagara](vfx-concept-to-niagara/skills/vfx-concept-to-niagara/SKILL.md) | 用 `$vfx-concept-to-niagara` 拆解水刃。指出原画定下了哪些轮廓，推演两种停刀后水滴的去向，说明怎样判断。先只给方案。 |
| 一段参考，想定位差距 | [UE 特效制作](Unreal-VFX-skill/skills/unreal-vfx/SKILL.md) | 用 `$unreal-vfx` 看这两段同步预览。找第一处动作错位，说明怎样区分主纹移动和遮罩显露。只分析文件。 |
| 已经做好的系统，需要局部返修 | [工序与回读](Unreal-VFX-skill/skills/unreal-vfx/references/workflow-gate.md) | 用 `$unreal-vfx` 在我指定的测试工程中，只改给定特效目录内的专属实例。保留相机、时长和共享材质，修正退场回亮。给我改动前后的同帧对照和可继续调节的参数。 |

最后一项要先说明实际工程、允许改动的资产和交付范围。仅讨论时保持只读。可以在后续消息明确授权，技能被自动发现不会授予写入权。开工前先备份工程，核对 [UE 版本与编辑器接口](Unreal-VFX-skill/skills/unreal-vfx/references/ue-compatibility.md)。需要归玥时使用工程中已获授权的实际父级，安装包不含商业材质。

## 怎么判断改动有没有用

1. **看空间。** 正面看见的重叠在低机位可能只剩薄片。用[同一时刻的四个视图](Unreal-VFX-skill/skills/unreal-vfx/references/scene.md#同一时刻看四个视口)核实每层朝向和厚度。多一层可见形状未必多一组独立运动。
2. **看交接。** 检查水刃退场的余雾时，先[逐个发射器独显](Unreal-VFX-skill/skills/unreal-vfx/references/workflow/emitter-review.md)，再看单个系统及合成。记录哪个细节从哪一拍开始看不见，标出能调整它的材质槽、输入或时间轴位置。
3. **看取舍。** 先定要保留的细节，再对照[实例输入与组合](Unreal-VFX-skill/skills/unreal-vfx/references/material-study.md)。例如把扰动归零，只让遮罩移动，观察同一处纹样是否仍在滑动。旧做法更合适时，恢复原输入并重验。

这两个技能版本在 UE 5.9 中做过手稿和视频两类试做。不同项目仍需在自己的镜头里验证。试做和离线测试都不能说明实际游戏的 GPU 开销，也不能代替成片验收。

## 安装、确认和退回

| 技能目录 | 新对话应读到的版本 |
| --- | --- |
| [Unreal-VFX-skill/skills/unreal-vfx](Unreal-VFX-skill/skills/unreal-vfx/) | `4.1.0+astra.14.2.review.1` |
| [vfx-concept-to-niagara/skills/vfx-concept-to-niagara](vfx-concept-to-niagara/skills/vfx-concept-to-niagara/) | `1.6+astra.14.2` |

结束或封存旧工序，将同名旧目录备份到技能搜索路径之外。按需复制表中的完整目录到 `$HOME/.agents/skills/`，使每个目录直接包含 `SKILL.md`。新建对话核对名称、路径和版本。切换回旧版时移出审阅版并整体恢复备份。工序指纹与写入许可不跨版本复用。预览版安装件名以 `-astra14.2-preview.zip` 结尾。旧版下载链接继续指向原版本。

两项改动可以单独查看。[制作端变更](Unreal-VFX-skill/CHANGELOG.md)说明了批号保护、动态证据和贴图选项。[拆解端变更](vfx-concept-to-niagara/CHANGELOG.md)解释了怎样从画面证据推演动作。英文资料和免费索引维持原状。

## 离线复测

在仓库根目录使用 Python 3.12 和 Pillow。检查真实视频时间戳时还需本机已有 ffprobe。以下命令只做离线验证。

```powershell
python -X utf8 -B tests/verify_astra.py
python -X utf8 -B -m unittest discover -s tests -v
python -X utf8 -B tests/check_material.py
```

从源码根目录运行以下命令可重建两个安装包、独立源码包、安装说明与 SHA-256 清单。输出目录需在源码目录之外，且创建前不存在。核对现有文件时只运行第二行，把目录换成仅含这五件文件的目录。

```powershell
python -X utf8 -B tests/verify_astra.py --pack ../astra-preview
python -X utf8 -B tests/verify_astra.py --check ../astra-preview
```

程序核对本地文档链接、入口、压缩包逐文件内容与摘要。回归测试使用合成记录，无法判定实际勾选的授权、UE 编译、材质接线或画面质量。真实交付还需核对保存重开、同机位播放、最终帧和受保护资产。

团队署名、原创许可和第三方来源分别见[开发声明](CONTRIBUTORS.md)、[根许可](LICENSE)和[第三方声明](Unreal-VFX-skill/skills/unreal-vfx/THIRD_PARTY_NOTICES.txt)。ArtSkill 继续暂停提供。
