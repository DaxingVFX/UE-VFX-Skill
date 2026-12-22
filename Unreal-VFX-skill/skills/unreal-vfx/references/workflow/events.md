# 对象、系统与画面证据

按所用对象查阅。回到[工序入口](../workflow-gate.md)。

## 对象清点与展示基准

字段由 Astra 整理。沿用原有证据和工序。检查工具只核声明、对应关系和记录完整性，不能识图、核实聊天授权或读取引擎。必须对照真实请求和画面。禁止替用户编造决定或漏报对象。

- 新建和结构返修在 start 顶层提供 `geometry` 对象，用单元名作键，列本批特效载体、特殊模型和要依赖的外部本体。确实没有填 `{}`。local 不涉及模型时可省。每项必须有 `kind`、`action`、`reason`。外部 `external` 仅 `reuse` 或 `anchor`。普通特效载体 `carrier` 允许 `build` 或 `reuse`。特殊特效主体 `special` 按下列分支。先读[分工与询问](../fx-boundary.md)。
- 未确认用 `pending`。可用 route 查看 `ask_before_build`，此时不需要预填未决定的模型动作。返回 `reroute: true` 时只提供预读和待问清单，未校验运动与投放。确定后补齐计划，必须再运行 route。**先问用户**。含待定对象的 start 拒绝写入。可把无依赖的独立成果单独规划，保留待办关系。明确选择后在 `decision` 写用户实际消息来源和针对该件的决定。`dcc-rig` 为授权新作骨骼，`existing-rig` 为复用骨骼，两者都需加入同名 models 和对应动作。`static` 只建整件静态形体，`reuse` 只用已有静态资产，`graphic` 为改用图案，`defer` 为用户决定暂缓。后两者不得列该实体的写入。局部返修禁止新建。若后续发现新特殊项，暂停依赖部分，先确认并重新规划，不得借辅助层带入。
- SQ 及整镜的 `stage` 记录沿用关卡与取景基准的稳定标识，实际尺度、曝光和允许的例外写入 asset_plan。finish proof 回读同一 `stage`，排除越界布景后才填 `stage_unchanged: true`。约定的镜头运动按原计划核对。纯资产不填 stage 和 sequence。
- 若结构制作的 SQ 主层只用一种 NS，在 `one_system` 写同一触发或重复引用的具体依据。多处独立触发不同效果必须分 NS。单次单效不为凑数拆开。参数 local 不重排系统。

```json
{
  "geometry": {
    "莲花": {"kind":"special","action":"pending","reason":"根部相连，内外瓣分组翻开并遮挡"},
    "环形波面": {"kind":"carrier","action":"build","reason":"展开后承载环向亮纹"},
    "挂接对象": {"kind":"external","action":"anchor","reason":"只需要释放点的世界变换"}
  }
}
```

### 事件和 SQ

- `deliver` 按实际交付选择。仅交单件或独立资产用 `asset`。完整演出新建或沿用可编辑 SQ 用 `sequence`。需交付成片用 `shot`，仍须提供原有 shot 规格、解码、实际视频及 frames 全部证据。后两种都要在开工顶层写 `sequence` 真实 Level Sequence 资产路径，不能用 `asset` 跳过 SQ 验收。
- 结构制作（new / revise）有 NS 时按[独立事件](../ns-layout.md)填写 `events`。键为独立效果类型，值含 `system`、`roles` 和序列任务的 `cues`。每个主层系统恰好对应一个事件类型。相同类型反复投放时共用系统，列出每次独立投放的唯一标识。纯资产省略 cues。roles 按独立模拟职责写，每一项对应一个发射器。共用模拟的多个 Renderer 合写一项，允许简单效果只有一项。只写本批主层需要的内容。职责名可提示动作，如“卷起后留在原地的泡沫”。在设计和试做里推演各自的出现、动力、材质与消退，无需把每条材质输入写成发射器。
- 以下片段示意两类独立效果、三次独立投放。cues 用投放 ID 作键，每项含稳定的锚点标识 anchor、位置朝向和坐标空间 pose、根 SQ 显示帧 [激活, 对齐] 的 frames。子序列先换算，亚帧用数值。

```json
{
  "deliver": "sequence", "sequence": "/Game/FX/SQ_Show.SQ_Show", "stage": "现有预览关卡 / 固定主机位",
  "systems": ["/Game/FX/NS_Gather.NS_Gather", "/Game/FX/NS_Arc.NS_Arc"],
  "events": {
    "聚合": {"system": "/Game/FX/NS_Gather.NS_Gather", "roles": ["向心粒子"], "cues": {"G1":{"anchor":"O","pose":"局部 Z+100 cm，朝 +X","frames":[0,13]}}},
    "弧光": {"system": "/Game/FX/NS_Arc.NS_Arc", "roles": ["笔腹", "早退锋线"], "cues": {
      "A1":{"anchor":"World","pose":"世界 (0,-60,100) cm，朝 +X","frames":[11,15]},
      "A2":{"anchor":"World","pose":"世界 (110,70,115) cm，偏转 25 度","frames":[17,21]}
    }}
  }
}
```

- main 与 finish 的独立 proof 在顶层另附 `emitter_roles`，按 NS 路径映射到“计划职责 → 实际发射器唯一标识”。例为 `{"/Game/FX/NS_Arc.NS_Arc":{"笔腹":"E_Body","早退锋线":"E_Edge"}}`。真实提交要覆盖当前所有系统。保留编译及堆栈原始字段。同一发射器的多种绘制写在同一职责内。新增同系统辅助发射器先按原规则登记 extras 与 extra_plan，在 finish 对应映射中补实际标识。主层通过后确需新增独立系统时，在 main 事件（非 proof）中用 `extra_events` 同样描述 additional_systems，不得与主层的事件名、资产、投放 ID 重复。local 不改结构，省略 events 和 emitter_roles。
- sequence 和 shot 的 finish proof 均需 `sequence` 与计划一致、`played: true`、`sequence_review` 写明实际独播、合播、回拖、重播和收尾观察。有 NS 时按[交付记录](records.md)提供 shot_bindings。非 local 还要在每条绑定内给出 `cue` 和 `life_cycle`（真实轨道与区间），逐个覆盖计划投放。重开后逐项回读 `anchor`、`frames` 与计划一致，另给 `pose` 实际位置与朝向、`placement_ok: true` 表示已按真实变换核对通过、`tail` 实际停发与余尾观察。脚本不计算场景变换。在原始预览中核对对齐时刻。单交 sequence 仍需有效预览，成片解码只用于 shot。

### 一次动作内的视觉层

按[层次](../core/layers.md)自主设计，用户无需指定层数。新建或结构返修中，`approach` 为 `named` 或 `creative` 且 motion 含 `sweep` 时，start 顶层写 `visual_layers`。确实需要单层时，改用 `single_layer_reason` 说明要保留的视觉特点。其余委托可选，local 仅核对原结构。特殊主体待确认时仍可先 route 查待问清单。

- 有 NS 且登记了 `visual_layers`，同时按[发射器核验](emitter-review.md)登记同名 `layer_intents`。每种单程主笔另按动作登记 `sweep_intent`，省略按主纹流过处理。
- `visual_layers` 按必要的视觉层命名，多事件可加事件前缀。同一个设计反复投放只写一份。每层用短句写出形状、空间或遮挡关系、进退节奏及调节入口。层数由画面决定，允许几个层共用一个发射器。写入对象仍按实际列入 `primary`，模拟职责仍按 `events.roles` 填写。
- 登记了 `visual_layers` 时，main 和 finish 的独立 proof 都写 `layer_review`，以本轮有效层名作键。按本阶段同机位、同刻静音及恢复的实测写出各层改变了什么。只比较亮度不足以判断前后关系。保留现场预览，勿照抄开工计划。脚本检查记录，视觉判断由执行者作出。
- 每个 NS 按 `systems` 顺序[单独播放](solo.md)，当前 NS 内允许在预先登记的范围里合成候选装饰。主层观察后才决定追加的装饰按 `extras` 和 `extra_plan` 处理，finish 在 `observed` 写合成后的作用。同一系统内补层不新增投放，也无需填 `extra_events`、`extra_sweep_cues`。

遇到共用输入且不能单独关闭的视觉层，独立可验的层照常写 `layer_review`。合看的部分另写 `layer_groups`，数组每条给 `layers`（至少两个层名）、`shared`（共享入口与未能隔离原因）和 `result`（实际对照差异）。两处合起来恰好覆盖本轮全部层，不能重叠。组合验证只证明合看结果，交付时注明未单验。不要为填表拆发射器。

示意同一动作中共享进度、各自塑形的两层。实际按题材决定取舍。

```json
{
  "sweep_intent":"flow",
  "layer_intents":{"云弧/卷头":"flow","云弧/背潮":"reveal"},
  "visual_layers": {
    "云弧/卷头": "中景云钩沿弧流入并移出，用主纹进度调速",
    "云弧/背潮": "背面宽潮迟半拍从下缘露出，调背潮相位与厚度"
  }
}
```

### 模型和弧光

motion 按实际变化选择，可组合。每种登记的动作在 main 和 finish 顶层 checks 中给同名实际观察。局部修改仅检查受影响部分。

- 集群加入 `swarm`，程序化模型或骨骼动作加入 `model`，两者都有就同时填。读[模型动画](../model-motion.md)。开工用 `models` 按单元名称列 `kind`、`driver`、`source`（实际来源或拟用源文件）。集群另写 `group` 描述群体驱动。多关节 jointed 只接受 dcc-rig 或 existing-rig。刚体 rigid 可用 niagara 或 transform，表面变化 surface 可用 material。已用骨骼的单元也可选上述骨骼驱动。禁止以其他类型掩盖多关节运动。
- 若用户已明确为某件特效飞鸟新做骨骼，geometry 同名项须先有 `special`、`dcc-rig`、依据及用户决定。模型示意见 `"models":{"飞鸟":{"kind":"jointed","driver":"dcc-rig","source":"Blender 工作副本 Bird.blend","group":"按稳定槽位聚散，翼拍独立相位"}}`。涉及骨骼时 main 和 finish 都要回读全体单元，禁止把错误的整件表演带入辅助阶段。其余模型在 finish 回读。proof 中 `model_checks` 用相同单元名逐项记录 `driver`、`unit`（实际姿态和复查结果）、`per_piece_keys: false`（已核实没有用逐零件变换键拼凑动作），集群另写 `group` 实测。骨骼分支另写 `mesh`、`skeleton`、`animation` 的实际路径及 `playback` 播放来源和实测结果。dcc-rig 另列 `source_file`、`export_file`。这些路径是回读中的字符串，无需把工程本体复制到工序目录。
- 单程贴片声明 `surface` 和 `sweep`，有曲线同时登记 `curve`。固定弧光须选 `fx-trail`。其他单程贴片用实际专项并写 `non_arc` 说明载体。实际历史 Ribbon 无单程显露的不用 sweep。按[贴片](../surface-design.md)和[单程偏移](../arc-sweep.md)复核。对单程主笔，每次用 `input` 写轴、通道、开关与时间源，`enter`、`middle`、`exit`、`replay` 各写带时刻的观察，并填 `passes: 1` 与 `wrap: false`。写进 finish proof 的 `sweep_check`。
- 每条 `sweep_check` 记录还要写 `mode`。主纹流入流出用 `flow`，在 `landmark` 写同一可辨认特征沿载体的三段相对位置，如云钩从弧根经过弧顶再移出末端。核实关掉伴层、内流与扰动后仍能读出主笔位移。固定图案逐段显隐用 `reveal`，在 `fixed` 写固定图形、位置参照与显露方向。动静并存用 `hybrid`，分别写这两项。按任务意图判断，要求主纹流过时不得拿固定图案显隐代替。伴层先后经过不增加主笔的 `passes`。
- 纯资产或 local 的 sweep_check 直接使用以上字段。非 local 的 sequence / shot 则在 start 提供 `"sweep_cues":["A1","A2"]`，覆盖使用单程主笔的 NS 的全部投放。finish 的 `sweep_check` 以这些 ID 为键，每个值是上述完整记录。若主层已声明 sweep 且新增辅助系统也要单程检查，在 main 事件加 `extra_sweep_cues` 列其投放 ID。对所有局部返修仍需在核查文字中覆盖各受影响处。
