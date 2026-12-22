# UE VFX Skill

**简体中文** · [English documentation and Skill downloads](en/README.md)（英文为未经验证的直译） · [讨论区](https://github.com/DaxingVFX/UE-VFX-Skill/discussions)

一套面向 Unreal Engine Niagara 的 AI 辅助特效制作工具。可以从参考视频拆解节奏和运动，也可以从一张设计稿规划特效的形态、材质、出场和消散，再回到工程里制作与复查。

**[Astra 14.2 中文双技能预览版](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/astra-14.2-preview)**　[Unreal VFX 制作包](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/astra-14.2-preview/unreal-vfx-astra14.2-preview.zip) · [Handoff 拆解包](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/astra-14.2-preview/vfx-concept-to-niagara-astra14.2-preview.zip) · [双技能源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/astra-14.2-preview/ue-vfx-skill-astra14.2-zh-source.zip)

[安装与回退](https://github.com/DaxingVFX/UE-VFX-Skill/blob/astra-14.2-preview/INSTALL.zh-CN.md) · [浏览 14.2 源码](https://github.com/DaxingVFX/UE-VFX-Skill/tree/astra-14.2-preview) · [反馈问题](https://github.com/DaxingVFX/UE-VFX-Skill/discussions)　预览版需要人工换角度检查峰值和消散。下方稳定版下载和英文版保持不变。

## 作品与工程实录 · Showcase

<p align="center">
  <a href="https://www.bilibili.com/video/BV1yVC2zwE4h/"><img src="https://github.com/user-attachments/assets/f3546f2b-5e5b-4b48-a271-83d88e4e2284" width="736" alt="炽轮三连 · 三颗火球环绕、依次出击并命中目标 | Three fireballs orbit, launch and strike in sequence"></a>
</p>

<p align="center">
  <strong>炽轮三连</strong>　UE 5.9 · Niagara · Handoff v1.6<br>
  <a href="https://www.bilibili.com/video/BV1yVC2zwE4h/">成片与设计稿 0:09</a>　·　<a href="https://www.bilibili.com/video/BV1cUCQzCEkY/">开源预告 0:52</a>　·　<a href="https://www.bilibili.com/video/BV1JdC9z2ESM/">开源正片 10:42</a>　·　<a href="#下载与安装">下载与安装</a>
</p>

<details>
<summary><strong>UE 工程实录 · 49 秒 ｜ Inside Niagara</strong></summary>

**换个视角，拆开一颗火球**

00:02 解锁相机，00:09 选中火球，00:19 查看拖尾材质，00:30 查看 Niagara 的尺寸和透明度曲线。最后回到 Sequencer，看三次出击如何错开。

https://github.com/user-attachments/assets/aac1ca9f-a336-45e8-a8c3-0e78e2afbc3a

**成片与四格设计稿 · 9 秒**

前 6 秒是 UE 渲染，后 3 秒是 AI 生成的四格设计稿。人物只标示站位。

https://github.com/user-attachments/assets/3fe0a6bf-2ad1-48a8-94a9-cf58c109786e

</details>

<details>
<summary><strong>水莲五版、法阵返修与火焰缺口 ｜ Iteration & review</strong></summary>

**水莲 · V2.0.1 至 V2.1.5** · [正片 01:48](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=108)

看水球落下时，花瓣与飞溅的水珠能否分开辨认。[03:00](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=180) 对比水球下调 4.6 厘米前后的轨迹。

https://github.com/user-attachments/assets/64414708-a609-476f-84c3-a0ed396886b6

**法阵 · 初稿与两轮返修** · [正片 03:43](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=223)

沿着左侧光线看它在哪里转向、与另一道光汇合。各轮 AI 评委不同，分数仅供这组案例复盘。

https://github.com/user-attachments/assets/f6789984-0e03-4dcd-bb2d-4f65ba1bcf10

**火焰 · 返修后还缺了什么** · [正片 04:16](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=256)

左右两侧的火焰衔接更准了，中心仍有缺口。后半段展示 V4 如何区分新建特效与接手旧工程。

https://github.com/user-attachments/assets/3bcc0ea7-f6e5-4788-86c5-cb7c73186115

早期参考对照 · [水莲与 UE 回放](https://www.bilibili.com/video/BV1FCCszAE4e/)（[参考原作 · Jie_v22](https://www.bilibili.com/video/BV1jM1qzaEsV/)） · [加入工程规范后的对照](https://www.bilibili.com/video/BV1TRywzJESH/)

</details>

<details>
<summary><strong>从四格设计稿到三次出击 ｜ Concept to Niagara</strong></summary>

**Handoff v1.6 · 空间与节奏** · [正片 05:19](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=319)

设计稿给出了依次出击的顺序。团队选择每隔 16 帧发射一颗，再从侧面检查前后遮挡和拖尾走势。

https://github.com/user-attachments/assets/2f17b6f3-5dc2-48a5-8a37-fd387f88dc86

**在时间线上找到第二颗火球** · [正片 08:33](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=513)

三次出击分别位于第 56、72、88 帧。片中用示意图说明如何定位第二颗，未展示现场改参后的回放。

https://github.com/user-attachments/assets/80edc515-3785-4dc3-8846-e1329064a1e4

</details>

<details>
<summary><strong>归玥材质与美术评审 ｜ Materials & art direction</strong></summary>

**Guiyue Free · 拆解拖尾材质** · [正片 07:09](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=429)

从焰心、外焰、闪光和拖尾找到对应贴图与材质参数。索引不含归玥材质资产。

https://github.com/user-attachments/assets/8efc8f60-ab22-4c46-9eee-94ca83cad553

**ArtSkill · 配色、形态和节奏**（[历史演示，Skill 暂时下架](ue-vfx-art-direction/README.md)） · [正片 07:55](https://www.bilibili.com/video/BV1JdC9z2ESM/?t=475)

先看观众的视线被哪一层吸引，再决定返修顺序。评分脚本只对输入分数加权，不会自行观看视频。

https://github.com/user-attachments/assets/c198ef25-e819-49f5-85be-03fe9a8f505a

</details>

<details>
<summary><strong>开源预告 · 52 秒 ｜ Trailer</strong></summary>

**水莲、法阵与炽轮三连**

快速浏览版本对照、设计稿、材质实例和 Niagara 曲线。此片拍摄于开源前。

https://github.com/user-attachments/assets/5a250b94-be6d-40d1-9788-8a8abe26baf4

感谢归玥提供材质架构，八一丨BAYI 提供特效指导。演示中的第三方素材仍适用各自的授权条件。

</details>

**UE 5.9 兼容性**　团队在 UE 5.9.0（CL 61469031）上用 Unreal VFX v4.1.0 完成过一次 Niagara 制作、Sequencer 编排和成片验收。使用前必须核对当前编辑器的可用工具和参数，详见 [Niagara 参数迁移表](Unreal-VFX-skill/skills/unreal-vfx/references/ue-compatibility.md#niagara)。

## 下载与安装

| Skill | 安装包 | 源码包 |
| --- | --- | --- |
| Unreal VFX · 视频复刻与工程检查 | [v4.1.1](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/unreal-vfx-v4.1.1-source.zip) |
| Handoff · 从设计稿规划 Niagara 动作 | [v1.6](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/vfx-concept-to-niagara-v1.6-source.zip) |
| Guiyue Free · 归玥免费版参数索引 | [适用材质 v5.7.2](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free.zip) | [源码](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/guiyue-free-source.zip) |
| ArtSkill · 特效美术设计与评审 | [暂时下架](ue-vfx-art-direction/README.md) | 暂停提供 |

首次使用请下载上表中需要的安装包，解压后把含有 `SKILL.md` 的同名目录放进 `$HOME/.agents/skills/`，然后新建对话。目前可下载的三个 Skill 均可单独安装。同一 Skill 的不同版本请选择其中一个，切换前请先备份旧版。

[Unreal VFX v4.1.1 更新说明](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v4.1.1) · [v4.1.1 校验清单](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v4.1.1/SHA256SUMS.txt)

[首发版本现提供的 14 个安装包及 3 个源码包](https://github.com/DaxingVFX/UE-VFX-Skill/releases/tag/v2026.12.14) · [首发 SHA-256 校验清单（含已下架的两项记录）](https://github.com/DaxingVFX/UE-VFX-Skill/releases/download/v2026.12.14/SHA256SUMS.txt)

请先备份 UE 工程，并在运行前确认允许修改的资产和目录。

## 共同作者

| Alex_yu | DaxingVFX | moyksk001 |
| :---: | :---: | :---: |
| [@Alexyu-boy](https://github.com/Alexyu-boy) | [@DaxingVFX](https://github.com/DaxingVFX) | [@moyksk001](https://github.com/moyksk001) |

三位作者共同参与了各项 Skill 的设计讨论、开发与迭代，贡献均等，署名不分先后。团队原创部分由三人共同署名，不按项目、版本或文件划分个人归属。

## 四个 Skill

| 项目 | 调用名 | 用途 |
| --- | --- | --- |
| [Unreal VFX](Unreal-VFX-skill/README.md) | `$unreal-vfx` | 拆解参考视频，制作 Niagara 特效，编排镜头并检查工程改动与成片 |
| [Handoff](vfx-concept-to-niagara/README.md) | `$vfx-concept-to-niagara` | 把原画与分镜拆成空间层次、运动节奏和材质变化，区分画面证据与设计推演 |
| [Guiyue Free](guiyue-free/README.md) | `$guiyue-free` | 查询归玥免费版 v5.7.2 母材质的开关、参数和动态通道 |
| [ArtSkill](ue-vfx-art-direction/README.md) | 暂时下架 | 特效美术设计与评审 |

[贡献与开发声明](CONTRIBUTORS.md) · [代码审查人](.github/CODEOWNERS) · [Unreal VFX 变更记录](Unreal-VFX-skill/CHANGELOG.md) · [Handoff 变更记录](vfx-concept-to-niagara/CHANGELOG.md)

## 开发与资料来源

团队使用 AI 辅助编写代码、整理资料、设计测试和审查修改。技术决策、结果核验与发布审核由团队负责。

- Unreal VFX 的部分资料和工具参考或沿用了 [Baylel-Games/unreal-vfx-skill](https://github.com/Baylel-Games/unreal-vfx-skill)、`UE-VFX-Production01_v1` 和 `game-vfx`。第三方内容保留原署名和适用的许可。
- Guiyue Free 只提供参数索引和使用说明，不包含归玥材质资产或付费内容。
- ArtSkill 参考网络教学视频、公开技术资料和美术案例整理。原课程及教学内容的权利归各自权利人所有，包内不含课程视频、音频、截图、字幕或配套工程资产。

## 许可证与适用范围

Alex_yu、DaxingVFX 和 moyksk001 共同署名的原创代码与文档按根目录 [MIT 许可证](LICENSE) 授权。使用、修改或分发这些内容时，请保留版权声明和许可全文。

- ArtSkill 的许可范围见[目录说明](ue-vfx-art-direction/README.md)。
- 第三方代码、资料、课程和资产的权利归各自权利人所有，适用各自的授权条件。根目录 MIT 许可证不为第三方内容另行授权。详见[共同署名与开发声明](CONTRIBUTORS.md)和[第三方声明](Unreal-VFX-skill/skills/unreal-vfx/THIRD_PARTY_NOTICES.txt)。

### 来源补充

团队确认，Unreal VFX 中与 `game-vfx` 共有的 9 篇参考文档由团队原创，`inspect_channels.py`、`uv_arc.py` 和 `find_textures.py` 三个脚本已取得再分发授权。原包保留了核对前的说明，以上述更新为准。上述三个脚本的再分发授权不代表团队有权将其改为 MIT 许可。
