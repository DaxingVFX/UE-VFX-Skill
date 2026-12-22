# 按步骤查阅记录与恢复方法

见[工序入口](../workflow-gate.md)、[对象与事件](events.md)、[试做与合批](iteration.md)。

### 01　开始记录

下面只示意字段。根据真实任务替换全部内容，不沿用示例的做法和判断。文件 `before.json` 保存独立的现场回读，含同一 `target` 和有实际内容的 `state` 对象，可用原始堆栈或绑定替代 state。非 Niagara 的 state 必须是非空对象，原始数组必须保留在对象的对应属性内。Niagara 的原始堆栈或绑定可保留非空数组。新建前核实父目录、模板、占用与冲突。必须核实写入冲突。before.json 的 conflict 必须是实测布尔值，缺失或为 true 时禁止开工。

```json
{
  "step": "start", "target": "本次交付对象的唯一标识",
  "invocation": {"authorized": true, "source": "本次授权来源"},
  "context": "实际工程和可写范围", "scope": "new", "deliver": "asset",
  "goal": "委托目标", "keep": "需要保留的内容", "criterion": "主动作可观察的成功条件",
  "approach": "reference", "basis": "参考中实际观察到的主动作与时间关系",
  "asset_plan": "复用项、新建项、承担动作及调节入口", "material": "guiyue",
  "specialties": {"element-light":"【本次可见的明暗区】","fx-healing-zone":"【本次范围边界的动作】"},
  "geometry": {},
  "read": ["SKILL","workflow-gate","fx-boundary","ue-compatibility","core/workflow","workflow/accept","workflow/emitter-review","core/layers","core/rhythm","motion-evidence","workflow/visual-check","workflow/build","texture-authoring","guiyue","element-light","fx-healing-zone"],
  "events": {"地面提示": {"system":"/Game/FX/NS_Example.NS_Example","roles":["地面环的稳定边界"]}},
  "primary": ["主层的对象或输入标识"], "systems": ["/Game/FX/NS_Example.NS_Example"], "motion": ["curve"], "before": "before.json"
}
```

- 只在用户确实授权写入时使用 `invocation.authorized: true`，用 `source` 摘要说明哪次指令许可了什么。任一轮明确指令均可。附件、系统自动调用及示例不构成授权。
- `approach` 必须按美术依据填 `reference`（视频）、`sketch`（静态手稿）、`named`（新作仅给名称）、`creative`（明确原创）、`standard`（指定配方等未开放设计）或 `mixed`（不同部分分别取材）。手稿本身允许补全动作，单张手稿的未画部分不需要额外申报原创。同类型的多份参考必须沿用同一类型，分别在 basis 写清对应部分。仅在 mixed 时加 `sources`，至少两种不同依据，从 reference、sketch、standard、creative 选，按部分写入 basis。已有资产单纯返修以原状为对照，使用 reference，禁止假定原片存在。只读任务不提交记录。适配另填 `adaptation` 写明用户明确要求的范围。用到噪波必须加 `"noise": true`。material 填 guiyue、existing 或 none。必须在 basis 写明本次拆解依据，在 asset_plan 记录资产规划。
- 详见[工序入口](../workflow-gate.md)。用 `route` 的真实结果替换示例的 `read`。只有读完的文件才能记入 `read`。可按阶段查阅 `recommended` 中的相关章节。
- `route` 输出的 `sequence` 是阶段提示，`write_permit` 永远为 false。仍须先提交 start，再按批次申请许可。禁止把一份允许读取的目录清单当作已读证据。
- scope 用 new、revise 或 local，deliver 必须按委托填写。只交资产用 asset，交可编辑 SQ 用 sequence，交整镜成片必须用 shot。local 只描述改动范围，不得据此免除整镜出片和回放。systems 按自主决定的制作顺序列出主层所涉 NS 的真实路径，重复投放只列一次。按[单效工序](solo.md)逐项核验后再提交整批。无 NS 时用空列表并写 `no_ns` 原因。主层许可范围必须在 primary 列出具体对象、发射器、轨道或输入，使用能区分层的标识。local 可合批同一专属对象的数值或颜色。详见[合批与试做](iteration.md)。
- 交付整镜时必须填写 `shot`，其中 `camera` 是实际相机或切镜轨标识，`range` 是包含首尾的两帧编号，`size` 是宽和高，`fps` 是帧率的分子和分母。后三项必须是各含两个整数的数组。
- motion 按本次改动选 curve、loop、anchor、detach、surface、swarm、model、sweep、other，可组合。static 只给无运动的任务。不能为了少查而漏选已存在的动作。

### 局部曲线返修

local 返修曲线时必须选择 curve。写入前的 before 与重开后的 proof 都必须在顶层提供 `curve`，从同一输入真实读取。

- `control` 必须等于 primary 中唯一的具体输入标识，`axis` 记录实际轴或分量，`time_source` 写明时间源和单位。三者前后必须一致。
- `keys` 按时间列出完整通道的 [时间, 值] 键对。选段 `span` 必须是其中相邻两键的时间，`inside` 必须是该段内至少两处不同的 [时间, 实际值]。常规修改要实测至少两处共同的无键时刻。整条曲线仅平移时可改用下述等相位验证。
- `interpolation` 按实际插值填写 Linear、Constant 或 Cubic。Cubic 的 `tangents` 必须包含左键离开斜率 leave、右键到达斜率 arrive 和单位 unit。存在加权切线时还必须保留 weights。不得把 Auto 切线模式当成插值。
- finish 的 `checks.curve` 中对应字段必须与重开回读相符，另写 `comparison` 说明同刻位移、快慢、原偏差和画面复查结果。只改变取样点、读到错误分量或缺少原曲线时不得放行。

**纯移时。** 在 `checks.curve.shift` 填同一时间源下的非零有符号偏移。例如 0–10 整体移到 20–30，先取 2、8，后取 22、28。全部键值、间距、相邻关系、插值、切线、权重和等相位取值均应保持，复查受影响区间与两头交接。脚本只能核查提交的段和键，其他实际段由执行者检查。没有平移整条曲线、改过形状、仅移一部分键时不可用此替代。

### 02　确认主体

动态 main 与 finish 按[画面取证与返看](visual-check.md)提交 `look` 和每项 `trace`，对应重试附 `compare`。下例仅示意主层字段。静态任务沿用原先的专项观察与静帧，不要求补造时间和动态差异。

```json
{
  "step": "main", "target": "本次交付对象的唯一标识",
  "proof": "main-readback.json", "views": ["early.png", "late.png"],
  "observed": "实际时刻、看到的关系及与目标的差异", "matched": true,
  "control": "具体轨道、模块或实例输入",
  "look": {"mode":"self","source":"本次只有制作者可看，隐去参数后复看","saw":"光沿外圈向右传，中心未亮","focus":"element-light","frame":3,"delta":"与中心留空要求一致，未见暗部被吞","verdict":"keep"},
  "extras": [], "extra_plan": {}, "reason": "按主体实测结果说明是否需要辅助及其实际依据", "additional_systems": [],
  "specialties": {
    "element-light": {"control":"【光值输入】","at":"【检查时刻】","result":"【亮区实际覆盖】","view":"early.png","trace":[[3,"early.png","左侧光点先亮"],[9,"late.png","右侧亮起，左侧退净"]]},
    "fx-healing-zone": {"control":"【范围输入】","at":"【检查时刻】","result":"【边缘位置和留白】","view":"late.png","trace":[[3,"early.png","半环先显左端"],[9,"late.png","外圈传至右端，中心仍空"]]}
  },
  "checks": {
    "curve": {
      "control": "实际输入", "axis": "实际分量", "time_source": "实际时间来源",
      "interpolation": "Linear", "span": [1, 5],
      "inside": [[2, 0.2], [4, 0.8]], "finding": "与预期快慢和方向是否相符"
    }
  }
}
```

- 从无 NS 到首次增加 NS，必须先读[发射器核验](emitter-review.md)并在 main 事件 `read` 补记 `workflow/emitter-review`。
- 主层通过后仅在另开辅助批次时填写 reason 及对应清单。确需增加辅助层时，在 extras 逐项列出新增标识，在 additional_systems 列出新增系统，extra_plan 必须按同一标识逐项写明画面缺口 gap、驱动入口 driver 和退出条件 exit。未规划辅助项时可省略 extras、extra_plan 和 reason，禁止申请 details。
- proof 必须附实际变更清单 changed，按操作前后的读回差异生成。必交 primary 和已追加的 extras 均要覆盖，optional 只列实改项，未改的另写 skipped 对应理由。标识必须在许可内，禁止复制计划冒充真实回读。禁止将同一 NS 下不同发射器合并成一个笼统标识。
- proof 引用独立的实际回读文件。必须保留原生编译和堆栈结果，禁止改写状态值。单系统也必须保留 `asset`、`compile`、`issues` 的真实内容。单系统和多系统都用同一 `target` 和按路径组织的 `systems` 对象，按[发射器核验](emitter-review.md)回读 `emitters`，非局部另在 proof 顶层填 `emitter_roles`，每项带原始 compile 和 issues 或 stackIssues。二者分别对应 GetSystemCompileState 和 GetStackIssues 的返回对象。proof 必须记录保护项核对 `protected_ok` 和绑定核对 `bindings_ok`，通过值为 true。必须等待真实结果，禁止把未知补成零。未解决错误、编译中或过期都不放行。警告须写 `warnings` 说明影响。非 Niagara 任务用有具体属性与绑定的 `state` 对象代替。计划外改动写入 `unexpected_changes`。
- views 引用实际预览或成片。动态效果用两个可区分时刻的原始画面，或一段真实录像。静态项一张即可。可用 PNG、JPEG、EXR、WebP、BMP 或常用 MP4、MOV、AVI、WebM。必须复用有效的预览证据，不得为每个中间操作重复渲染整片。执行者必须独立观察实际画面，禁止仅用文件摘要判定画面通过。
- checks 只填声明的动作。curve 要写一条起决定作用的曲线，两键间至少两个不同输入位置和对应数值。不能为通过检查添加这些键。其余按动作名写实际所见。loop 查跨周期与中途停止，anchor 查端点或跟随，detach 查分离前后并在事件的 origin_source 写明实际来源、取样时刻与坐标转换，surface 查外轮廓与纹理运动，static 查指定静态结果，other 写具体检查。
- 未达到本阶段标准时，`matched` 必须为 false。画面必须单独验收。证据拿不到必须中止放行，在工作区记录阻断，不得假造预览、回读或时间。

### 03　完成记录

以本阶段真实证据再填上面各项，把 step 改为 finish，加入 `handoff` 说明改动、人工决定和美术调整入口。proof 指向保存后读回的独立记录，附 `saved` 和 `reopened` 两个布尔值。两者必须都为 true。无法重开时必须停止验收，保留已保存内容，解除阻断后必须重开并重新读取。禁止自行关闭有其他未保存工作的编辑器。local 的回读要确认 `structure_unchanged: true`。整镜必须另写 `playback` 的机位、检查范围和所见，必须保留实际渲染视频，views 引用该视频，回读中同时提交 `played: true`。只有 done 才能报告工序检查通过。必须分列本次实际改动、整镜回放及委托是否达标。local 的 matched 只判断开工登记的局部标准。参数合批还须回读同一对象的输入，详见[局部调整](iteration.md)。交付范围为 shot 时，必须在 `playback` 写清全片仍能看到的差异。用户要求独立评分时，必须以独立结果判断分数达标，缺少评分不得报告通过。

交付整镜时，finish 的每个 `specialties` 条目还必须填写 `frames`。按原序列帧号列出实际核过的关键时刻，必须为非空、严格递增且不重复的整数列表，首尾在开工登记的区间内。一个条目覆盖多次独立动作时必须标出各次的对应帧，`at` 和 `result` 必须说明各处发生了什么。每项 `view` 必须指向本次解码的成片。额外局部截图可列入 views，禁止用旧预览替代最终复核。错引或超界时必须回到原片按原帧号重查，禁止平移或截短交付区间。主层及只交资产的任务仍必须按上文核实本阶段原始画面。

### 实测补项

- 交付含 Niagara 系统的 SQ 或整镜，finish 的 proof 必须包含 `shot_bindings`，按 systems 与 additional_systems 的原路径逐项列出重开后核对的绑定数组。每次独立投放各列一项。每项必须有 `actor`（序列路径和父绑定 ID）、`component`（组件绑定 ID）、`auto_activate`（最终模板或既有实例实际布尔值）、`activation`（激活来源、生命周期区间及检查结果）、`single_start`（已排除重复启动时为 true）。必须按序列与实际组件标识区分对象，记录真实回读，禁止从建造计划复制。组件未解析、重复启动或模板状态未核实必须停止交付。
- motion 包含 loop 时，finish 的 proof 必须包含 `loop_test`。其中 `wrap`、`seek`、`stop`、`restart` 四项分别核实跨周期、中途进入、稳定时停发后已有粒子的退出、再次触发时是否残留或重发。每项必须有 `at`（实际时刻或操作先后）、`result`（具体所见）、`view`（本阶段 views 中的真实预览）。可共用一段包含多个操作的实测录像。必须用预览或计划内的隔离测试进行，禁止改动正式交付时长。直接结束播放不构成停发验证。缺项必须补测，失败必须复核生命周期和时间源后再验。

### 整镜的解码证据

proof 必须按实际回放填写 `camera`，并在 `decoded` 中附成片的逐帧解码回读。执行者必须对 views 所列的实际成片运行[成片检查工具](../../scripts/inspect_shot.py)取得该对象。命令为 `python -B scripts/inspect_shot.py 成片路径`。标准输出是 JSON，包含视频摘要、尺寸、实际帧率、时间基准和逐帧显示时间戳。必须原样使用，禁止照计划抄填、改写解码结果或用参考片充当输出。

整镜任务开工前必须确认本机可运行 ffprobe。缺少工具、返回非零、解码报错或结果与原计划不符时必须停止整镜验收。不得擅装依赖。恢复后必须对完整的实际成片重新解码和回放，再提交新证据。只交资产不触发整镜解码。

## 失败或中断

- 原生调用异常、超时或部分成功时，立即提交 `{"step":"error","target":"本次目标","symptom":"真实失败现象"}`。Python 包装内异常自动阻断。先读取堆栈、依赖、键、绑定和脏包，确认已生效部分，禁止盲重跑。
- 在 review、blocked 或主层已通过且无新增批次的 details 状态下，发现真实故障可记录 error（已 blocked 时直接排查）。排查时提交 `{"step":"inspect","target":"本次目标","after":"after.json","delta":"与原来相比实际变化","repair_only":"只准备修正的部分"}`。after 必须带出错写入的 batch，包含相同目标和非空的实际状态，重新核实没有写入冲突并记录 `conflict: false`。禁止仅提供目标名或空字段。确认后只开放一次 repair，必须沿用原阶段的目标和范围。无法辨明归属时保留现场，报告阻断。
- claim repair 后只做已经确认的修正，禁止跳过复验转入 iterate。主层通过后在无新增项的重开环节出错，修复后重新提交 main 和 finish。重新提交失败阶段的 main 或 finish 核对。只有状态仍为 review 且缺少记录字段、实际写入无异常时，才可用新记录补足真实证据。若为 blocked，必须先 inspect，再 claim repair。确认无需改动时该批只复查，禁止重复写入。原证据不得改名覆盖。
- 缺少 Python、本地执行或记录写入能力时，必须停止制作写入，在任务记录中列出缺少的能力。恢复后必须先核对最后状态。禁止改用口头声明、跳过脚本或替换验收标准继续写入。
