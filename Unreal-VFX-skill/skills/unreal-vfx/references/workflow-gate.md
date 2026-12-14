# 自动化制作的工序检查

这页给执行制作的智能体使用。用户按 README 指定 Skill 和目标。不得让用户填写记录、提醒步骤或手动运行工具。没有真实制作意图时保持只读，不建记录。

## 每一批怎样开始

所有制作批次在写入前必须使用 [workflow_gate.py](../scripts/workflow_gate.py)。它只用 Python 标准库，在本次工作目录内记录状态，不启动 UE、不调用网络、不安装依赖。已有编辑器接口照常用。核对范围、收集证据和判断画面由制作者负责。

1. 必须在本次工作区单独准备一个记录目录。放在工程的 Content 和技能目录之外。必须只放本轮实际证据，使用相对文件名。工序文件只追加。不得覆盖既有证据、删记录、换目录重来或复用别轮的通过记录。文件名中的数字只是示例。
2. 将当前阶段说明写成 UTF-8 JSON，调用 `python -B scripts/workflow_gate.py submit 工作目录/01.json`。后续命令也从技能包根目录执行，或用脚本的真实完整路径。先读返回结果，再决定下一步。非零退出或 STOP 时必须停止该阶段写入。用 `python -B scripts/workflow_gate.py status 工作目录` 查当前阶段。
3. **每次写入前必须取得本批许可**。原生界面或直接调用编辑器工具时，先执行 `python -B scripts/workflow_gate.py claim 工作目录 main 目标`。替换阶段和目标，目标与记录完全相同。命令失败禁止写入。获准只执行这一个阶段的一批动作，随即回读。此时状态为 `review`，再次申请写入会被拒绝。
4. 自写自动化时，把许可检查放在执行写入的进程里。用以下方式包住一个阶段，不再另调 claim。变量用实际路径，先确认调用的脚本没有导入即写入的副作用。

```python
import runpy
gate = runpy.run_path(str(skill_root / "scripts" / "workflow_gate.py"))
begin_batch = gate["writing"]
with begin_batch(run_dir, "main", target) as batch:
    build_primary_layer()
    # 在本批回读的外层记录 batch，保留引擎返回值
```

claim 返回本批唯一编号 `batch`，writing 在进入时交出同一用途的编号。必须在实际回读文件顶层写入该编号，禁止改造旧记录。start 的 before 必须为本次独立基线，不得带旧编号。主层通过后没有新操作时，finish 沿用主层编号并提供保存重开后的独立回读。重开回读必须有独立文件和实际新证据，保留本次读取的时间或会话标识。禁止更名、复制、改写旧回读。修复必须用新编号。

异常会留下阻断状态。进程中断也不能自动取得第二次许可。必须在实际提交写入的进程中检查。进程无法读取工序目录时禁止提交，恢复目录访问后必须重新核实状态。禁止把主层、辅助层、验收包装成一次无条件运行的批次。定向保存属于写入，必须随获准的该批对象完成。重开核验必须只读。

## 提交步骤

每批必须在取得许可前确定本批对象和操作。等待导入、编译、渲染结束与只读回查不构成新写入。异步回调只可继续本批已列明的操作。观察预览后决定新增调整时，必须先提交本批回读与差异，按 inspect 核准修正范围后取得新的 repair 许可。禁止把多次试改装进一批许可，禁止借修正扩大原定范围。

| 阶段 | 最少记录 | 允许继续的内容 |
| --- | --- | --- |
| start | 真实工程与范围、目标、保留项、成功条件、动作类型和写入前状态 | 新建或结构返修只开放 main。一次局部调整只开放 local |
| main | 主层回读、观察画面、运动证据、可调整入口和明确判断 | 符合标准才开放 details。主层已经完整可直接验收 |
| finish | 实际保存、回读、改动区间、可编辑入口和局限。整镜还要核实回放 | done 才能在自动化结果中报告工序完成 |

`main` 和 `details` 之间必须有一次真实的停止、观察和判断。确认主层已满足全部要求且没有辅助项、没有后续写入时，必须提交带 `"no_more_changes": true` 的 finish。需要加辅助层时，先 claim details 再做辅助。仅修改一个既有值或同项曲线且不改结构时，必须完成 start 中的拆解和规划，使用 local 对该项制作并验收，以 finish 核对该项的主动作、实际画面与保存结果。禁止把整段制作标成 local。多镜头可按独立交付单元分开，不给每个粒子单设流程。

### 如何选专项与核对结果

1. 必须根据主文件索引和实际画面拆出元素、动作与交接关系。执行 `python -B scripts/workflow_gate.py catalog` 可查看文件名。开工草稿的 `specialties` 必须用文档名作键、对象与可观察依据作值，至少各有一项 `element-` 和 `fx-`。同一专项影响多个对象时必须逐个写明。标准制作依据委托和配方，返修只登记本次影响范围。不得用通用条目掩盖已有明确专项。
2. 必须先执行 `python -B scripts/workflow_gate.py route 工作目录/草稿.json`。草稿按 start 填写，允许先不填 read。该命令列出按声明确定的最低必读清单和 `studies` 技法索引，不写状态或发放许可。索引按专项显示试制章节与原有技法入口，不能替代 `required` 的完整阅读，不能将查阅一个章节登记为读完全文。必须完整读取这些文件及其他适用规则，再把真实名称写入 read，单独提交 start。申报循环时必须同时有 motion 的 loop 和 fx-loop，离体时必须同时有 detach 和 fx-breakup。缺项、错名或不一致必须重新核实画面并修正草稿。禁止删减实际动作换取放行。
3. main 与 finish 顶层都必须填写同名 `specialties` 对象。每个键必须与 start 一致，值改为包含 `control`、`at`、`result`、`view` 四项的对象。必须分别写清可调整的真实输入、对应帧或时刻、画面判断和本阶段 views 中的一个原始文件名。多项共用预览时必须指出各自的观察结果。静态项写检查状态和机位。主层时尚未制作的辅助动作必须检查主层的触发位置与时序，把实际缺口列入 extra_plan，禁止提前做或声称已看到辅助层。finish 必须复核最终作用和交接。local 直接在 finish 复核该项。
4. 检查工具核对声明、规范摘要与证据关联。执行者必须另查遗漏的对象、观察时刻和内容真伪。错引、重复、照抄开工依据或画面不能支持判断时禁止放行。记录错误必须查原始证据后另交更正记录。实际结果不达标必须执行异常核查和修复，复查该项及受影响的交接。工作中发现漏选时必须封存原记录，以上一轮真实现状为新基线，在新的修订工序中关联原目录和未通过项，禁止用换目录清除失败。

### 01　开始记录

下面只示意字段。根据真实任务替换全部内容，不沿用示例的做法和判断。文件 `before.json` 保存独立的现场回读，含同一 `target` 和有实际内容的 `state` 对象，可用原始堆栈或绑定替代 state。非 Niagara 的 state 必须是非空对象，原始数组必须保留在对象的对应属性内。Niagara 的原始堆栈或绑定可保留非空数组。新建前核实父目录、模板、占用与冲突。必须核实写入冲突。before.json 的 conflict 必须是实测布尔值，缺失或为 true 时禁止开工。

```json
{
  "step": "start", "target": "本次交付对象的唯一标识",
  "invocation": {"skill": "$unreal-vfx", "first_message": true, "strict": true, "source": "首条指令的真实来源"},
  "context": "实际工程和可写范围", "scope": "new", "deliver": "asset",
  "goal": "委托目标", "keep": "需要保留的内容", "criterion": "主动作可观察的成功条件",
  "approach": "reference", "basis": "参考中实际观察到的主动作与时间关系",
  "asset_plan": "复用项、新建项、承担动作及调节入口", "material": "guiyue",
  "specialties": {"element-light":"【本次可见的明暗区】","fx-healing-zone":"【本次范围边界的动作】"},
  "read": ["core/rhythm","core/layers","core/workflow","workflow/build","workflow/accept","element-light","fx-healing-zone","SKILL","workflow-gate","design","assets","ue-compatibility","reference-match","guiyue","niagara","motion-curves"],
  "primary": ["主层的对象或输入标识"], "systems": ["/Game/FX/NS_Example.NS_Example"], "motion": ["curve"], "before": "before.json"
}
```

- 必须核实首条用户消息点名 `$unreal-vfx` 并要求严格遵循流程和技术规范，按实际核对结果填写 invocation。不得把系统自动加载、示例、后续消息或执行者自行声明当作用户首条指令。必须记录首条指令的真实来源。独立测试必须保留原始测试委托，禁止把转交的测试提示冒充用户本人原话。任一条件不成立必须停止制作。
- `approach` 必须按美术依据填 `reference`（视频）、`sketch`（静态手稿）、`named`（新作仅给名称）、`creative`（明确原创）、`standard`（指定配方等未开放设计）或 `mixed`（不同部分分别取材）。手稿本身允许补全动作，单张手稿的未画部分不需要额外申报原创。同类型的多份参考必须沿用同一类型，分别在 basis 写清对应部分。仅在 mixed 时加 `sources`，至少两种不同依据，从 reference、sketch、standard、creative 选，按部分写入 basis。已有资产单纯返修以原状为对照，使用 reference，禁止假定原片存在。只读任务不提交记录。适配另填 `adaptation` 写明用户明确要求的范围。用到噪波必须加 `"noise": true`。material 填 guiyue、existing 或 none。必须在 basis 写明本次拆解依据，在 asset_plan 记录资产规划。
- read 必须列出已完整读过的规范名，不带扩展名。必读 SKILL、workflow-gate、design、assets、ue-compatibility、core/rhythm、core/layers、core/workflow、workflow/build、workflow/accept。手稿加 art/sketch 和 reference-match。适配加 workflow/adapt 和 scene。表面运动、火、水、气流及噪波加 tech/noise。子目录用正斜线，不加 references/ 前缀。混合来源取并集。标准制作加 effect-recipes，有参考、混合制作或返修加 reference-match，镜头或返修加 shot-review。归玥加 guiyue，Niagara、跟随和循环加 niagara，曲线加 motion-curves，表面运动加 single-particle、uv-motion 和 material-motion，脱离加 niagara 和 material-motion。其他适用规范按主文件完整读取并列入。工具核对文档、版本摘要与声明清单，禁止未读先填。
- `route` 输出的 `sequence` 是阶段提示，`write_permit` 永远为 false。仍须先提交 start，再按批次申请许可。禁止把一份允许读取的目录清单当作已读证据。
- scope 用 new、revise 或 local，deliver 必须按委托填写。仅交付资产或局部修正用 asset，交付整镜必须用 shot。local 只描述改动范围，不得据此免除整镜出片和回放。systems 列出主层所涉 NS 的真实路径。无 NS 时用空列表并写 `no_ns` 原因。主层许可范围必须在 primary 列出具体对象、发射器、轨道或输入，使用能区分层的标识。local 必须仅列一项。
- 交付整镜时必须填写 `shot`，其中 `camera` 是实际相机或切镜轨标识，`range` 是包含首尾的两帧编号，`size` 是宽和高，`fps` 是帧率的分子和分母。后三项必须是各含两个整数的数组。
- motion 按本次改动选 curve、loop、anchor、detach、surface、other，可组合。static 只给无运动的任务。不能为了少查而漏选已存在的动作。

### 局部曲线返修

local 返修曲线时必须选择 curve。写入前的 before 与重开后的 proof 都必须在顶层提供 `curve`，从同一输入真实读取。

- `control` 必须等于 primary 中唯一的具体输入标识，`axis` 记录实际轴或分量，`time_source` 写明时间源和单位。三者前后必须一致。
- `keys` 按时间列出完整通道的 [时间, 值] 键对。选段 `span` 必须是其中相邻两键的时间，`inside` 必须是该段内至少两处不同的 [时间, 实际值]。必须在改前和重开后至少保留两处共同的无键取样时刻。预定移动键时必须先选新旧段重合区内的时刻。若新旧段无可比区间，禁止冒充同刻对照，必须先重新确定能比较的受影响段。
- `interpolation` 按实际插值填写 Linear、Constant 或 Cubic。Cubic 的 `tangents` 必须包含左键离开斜率 leave、右键到达斜率 arrive 和单位 unit。存在加权切线时还必须保留 weights。不得把 Auto 切线模式当成插值。
- finish 的 `checks.curve` 中对应字段必须与重开回读相符，另写 `comparison` 说明同刻位移、快慢、原偏差和画面复查结果。只改变取样点、读到错误分量或缺少原曲线时不得放行。

### 02　确认主体

```json
{
  "step": "main", "target": "本次交付对象的唯一标识",
  "proof": "main-readback.json", "views": ["early.png", "late.png"],
  "observed": "实际时刻、看到的关系及与目标的差异", "matched": true,
  "control": "具体轨道、模块或实例输入",
  "extras": [], "extra_plan": {}, "reason": "按主体实测结果说明是否需要辅助及其实际依据", "additional_systems": [],
  "specialties": {
    "element-light": {"control":"【光值输入】","at":"【检查时刻】","result":"【亮区实际覆盖】","view":"early.png"},
    "fx-healing-zone": {"control":"【范围输入】","at":"【检查时刻】","result":"【边缘位置和留白】","view":"late.png"}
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

- 主层验收通过时必须填写 extras 和 reason。确需增加辅助层时，在 extras 逐项列出新增标识，在 additional_systems 列出新增系统，extra_plan 必须按同一标识逐项写明画面缺口 gap、驱动入口 driver 和退出条件 exit。未规划辅助项时 extras 必须为空列表、extra_plan 为空对象，禁止申请 details。
- proof 必须附实际变更清单 changed，按操作前后的读回差异生成。主层仅含 primary 的项目，正式验收覆盖本次主层及批准的辅助项。标识必须与计划一一对应，禁止复制计划冒充真实回读。禁止将同一 NS 下不同发射器合并成一个笼统标识。
- proof 引用独立的实际回读文件。必须保留原生编译和堆栈结果，禁止改写状态值。单系统必须保留 `asset`、`compile`、`issues` 的真实内容。多系统用同一 `target` 和按路径组织的 `systems` 对象，每项带原始 compile 和 issues 或 stackIssues。二者分别对应 GetSystemCompileState 和 GetStackIssues 的返回对象。proof 必须记录保护项核对 `protected_ok` 和绑定核对 `bindings_ok`，通过值为 true。必须等待真实结果，禁止把未知补成零。未解决错误、编译中或过期都不放行。警告须写 `warnings` 说明影响。非 Niagara 任务用有具体属性与绑定的 `state` 对象代替。计划外改动写入 `unexpected_changes`。
- views 引用实际预览或成片。动态效果用两个可区分时刻的原始画面，或一段真实录像。静态项一张即可。可用 PNG、JPEG、EXR、WebP、BMP 或常用 MP4、MOV、AVI、WebM。必须复用有效的预览证据，不得为每个中间操作重复渲染整片。执行者必须独立观察实际画面，禁止仅用文件摘要判定画面通过。
- checks 只填声明的动作。curve 要写一条起决定作用的曲线，两键间至少两个不同输入位置和对应数值。不能为通过检查添加这些键。其余按动作名写实际所见。loop 查跨周期与中途停止，anchor 查端点或跟随，detach 查分离前后并在事件的 origin_source 写明实际来源、取样时刻与坐标转换，surface 查外轮廓与纹理运动，static 查指定静态结果，other 写具体检查。
- 未达到本阶段标准时，`matched` 必须为 false。画面必须单独验收。证据拿不到必须中止放行，在工作区记录阻断，不得假造预览、回读或时间。

### 03　完成记录

以本阶段真实证据再填上面各项，把 step 改为 finish，加入 `handoff` 说明改动、人工决定和美术调整入口。proof 指向保存后读回的独立记录，附 `saved` 和 `reopened` 两个布尔值。两者必须都为 true。无法重开时必须停止验收，保留已保存内容，解除阻断后必须重开并重新读取。禁止自行关闭有其他未保存工作的编辑器。local 的回读要确认 `structure_unchanged: true`。整镜必须另写 `playback` 的机位、检查范围和所见，必须保留实际渲染视频，views 引用该视频，回读中同时提交 `played: true`。只有 done 才能报告工序检查通过。必须分列本次实际改动、整镜回放及委托是否达标。local 的 matched 只判断开工登记的局部标准。交付范围为 shot 时，必须在 `playback` 写清全片仍能看到的差异。用户要求独立评分时，必须以独立结果判断分数达标，缺少评分不得报告通过。

交付整镜时，finish 的每个 `specialties` 条目还必须填写 `frames`。按原序列帧号列出实际核过的关键时刻，必须为非空、严格递增且不重复的整数列表，首尾在开工登记的区间内。一个条目覆盖多次独立动作时必须标出各次的对应帧，`at` 和 `result` 必须说明各处发生了什么。每项 `view` 必须指向本次解码的成片。额外局部截图可列入 views，禁止用旧预览替代最终复核。错引或超界时必须回到原片按原帧号重查，禁止平移或截短交付区间。主层及只交资产的任务仍必须按上文核实本阶段原始画面。

### 实测补项

- 交付含 Niagara 系统的整镜，finish 的 proof 必须包含 `shot_bindings`，按 systems 与 additional_systems 的原路径逐项列出重开后核对的绑定数组。每次独立投放各列一项。每项必须有 `actor`（序列路径和父绑定 ID）、`component`（组件绑定 ID）、`auto_activate`（最终模板或既有实例实际布尔值）、`activation`（激活来源、生命周期区间及检查结果）、`single_start`（已排除重复启动时为 true）。必须按序列与实际组件标识区分对象，记录真实回读，禁止从建造计划复制。组件未解析、重复启动或模板状态未核实必须停止交付。
- motion 包含 loop 时，finish 的 proof 必须包含 `loop_test`。其中 `wrap`、`seek`、`stop`、`restart` 四项分别核实跨周期、中途进入、稳定时停发后已有粒子的退出、再次触发时是否残留或重发。每项必须有 `at`（实际时刻或操作先后）、`result`（具体所见）、`view`（本阶段 views 中的真实预览）。可共用一段包含多个操作的实测录像。必须用预览或计划内的隔离测试进行，禁止改动正式交付时长。直接结束播放不构成停发验证。缺项必须补测，失败必须复核生命周期和时间源后再验。

### 整镜的解码证据

proof 必须按实际回放填写 `camera`，并在 `decoded` 中附成片的逐帧解码回读。执行者必须对 views 所列的实际成片运行[成片检查工具](../scripts/inspect_shot.py)取得该对象。命令为 `python -B scripts/inspect_shot.py 成片路径`。标准输出是 JSON，包含视频摘要、尺寸、实际帧率、时间基准和逐帧显示时间戳。必须原样使用，禁止照计划抄填、改写解码结果或用参考片充当输出。

整镜任务开工前必须确认本机可运行 ffprobe。缺少工具、返回非零、解码报错或结果与原计划不符时必须停止整镜验收。不得擅装依赖。恢复后必须对完整的实际成片重新解码和回放，再提交新证据。只交资产不触发整镜解码。

## 失败或中断

- 原生调用异常、超时或部分成功时，立即提交 `{"step":"error","target":"本次目标","symptom":"真实失败现象"}`。Python 包装内异常自动阻断。先读取堆栈、依赖、键、绑定和脏包，确认已生效部分，禁止盲重跑。
- review 或 blocked 状态下提交 `{"step":"inspect","target":"本次目标","after":"after.json","delta":"与原来相比实际变化","repair_only":"只准备修正的部分"}`。after 必须带出错写入的 batch，包含相同目标和非空的实际状态，重新核实没有写入冲突并记录 `conflict: false`。禁止仅提供目标名或空字段。确认后只开放一次 repair，必须沿用原阶段的目标和范围。无法辨明归属时保留现场，报告阻断。
- claim repair 后只做已经确认的修正。重新提交失败阶段的 main 或 finish 核对。只有状态仍为 review 且缺少记录字段、实际写入无异常时，才可用新记录补足真实证据。若为 blocked，必须先 inspect，再 claim repair。确认无需改动时该批只复查，禁止重复写入。原证据不得改名覆盖。
- 缺少 Python、本地执行或记录写入能力时，必须停止制作写入，在任务记录中列出缺少的能力。恢复后必须先核对最后状态。禁止改用口头声明、跳过脚本或替换验收标准继续写入。
