# 自动化制作的工序检查

只读方案不建工序。用户已授权实际制作时，由 Astra 填写和维护记录。脚本只校验本地申报、文件一致性和工序关系，不能确认用户意图或直接看到 UE 画面。只对适用字段取真实证据。

## 先按任务选读

动态任务的 `route` 指向[动作推演与边界](motion-evidence.md)和[画面取证](workflow/visual-check.md)。开工先把观察、可能解释和可推翻的预测分别写进原有依据、资产计划和成功条件。当前系统看 `art_focus`，整批回看见 `visual_check`。动态独显与动态专项必须提交 `trace`，动态 main 和 finish 必须另有首读 `look`，返看用 `compare` 关联前后。具体触发和格式见[取证说明](workflow/visual-check.md)。

1. 准备草稿。按[开始示例](workflow/records.md)填写目标、实际授权来源、保留项、成功条件、动作和可写对象。局部用 `local`，结构制作选 `new` 或 `revise`。简单参数改动可直接看[局部合批](workflow/iteration.md)。特殊主体、事件和 SQ、单程运动及模型按[对应说明](workflow/events.md)核对。
2. 在技能根目录运行 `python -B scripts/workflow_gate.py route 工作目录/草稿.json`。可先省略 `read`。遇到 `ask_before_build` 只暂停待定对象及依赖，确认后重新 route，独立项可分开推进。route 只列清单，永远不发写入许可。
3. `required` 为本次需要掌握并读完的核心文档，`read` 登记真实读过的文件名，不带后缀。同一上下文仍有内容且版本相同时可复用。`recommended` 是分支资料，按 `studies` 和具体操作查相应段落，如调曲线查插值，做材质查实际采样与父级，做 SQ 查绑定。查过一节不能登记为通读。必需的工程核对和专项验收不因分段阅读而省略。
4. 元素与动作用 `catalog` 查名。按实际形态与运动各选至少一项，循环和离体分别配 `fx-loop`、`fx-breakup`。已锁定对象的纯静态局部调值仅交资产时，可省略专项。其余任务按 `specialties` 分别记录识别依据，验收每项填实际 `control / at / result / view`，指向本阶段的真实预览。结论可以一致。整镜另填原序列帧号。新增动作先按[试做说明](workflow/iteration.md)补齐，不得伪造旧记录。

动态新建和结构修改从规划到验收按[不同做法的选择](technique-choice.md)执行。`trial.choice` 结合任务来源给出同一判断基准、可撤回对象和当前要做的对照。已有重试时以 `compare_to` 为最近一版，按[回选规则](workflow/iteration.md#选回较早的实现)实际重采。提示不能扩大可写范围，不能代替试做或作为通过材料。

**结合 `trial.inside` 找实例内能改善的地方。** 在现有工序中按适用的任务和所属系统给出提示。对声明使用材质的动态新建、结构返修，涉及表面、单程或明确的流过、显露、混合、变化意图时，[实例内的试做与取舍](material-study.md)即 `material-study` 列入必读。长篇 `material-motion` 保持按需查阅。中途按原授权新增此类检查或变更意图时，按原工序先补读再申报。提示只引用计划，不能据此推断存在某个参数。没有层名时按真实绘制追查。局部只核原范围，静态不做动态试验，未核实与修复先恢复原有条件。

**把 `trial` 用在下一步。** 正常规划的 `route.trial`、逐个独播中的 `art_focus.trial` 与动态合成的 `visual_check.trial` 随任务、阶段和实际投放给出提醒。它们引用当前保留项和验收预期，不用回填，不能发许可或宣告通过。接到提示就按真实画面选择最有区分力的动作，避免把提示抄成结论。成组特征见[个体差异](particle-variation.md)，首读后可按需[逐帧测量](trace-regions.md)。纯原片复刻中途发现漏查可用[原片补查](workflow/iteration.md#原片复刻中途发现漏查)。

动态材质的 `route` 和当前单效的 `art_focus` 可带 `transition`。它按委托提示哪些地方可试[次纹](material-motion.md#让第二张纹理参与主图)或[流动溶解](fx-dissolve.md#让破口流动又不长回)，无需回填，不扩展写入范围。只在确实采用相应动作时按原流程登记专项。

动态参考的 `recommended` 可含[对时工具说明](reference-time.md)。美术重试或合播返看时，`art_focus.review` 可提示[同条件比较](workflow/iteration.md#让下一次试验解决一个问题)和[按需查证](design.md#带着画面问题查资料)。这些建议不触发网络访问，不要求回填，不增加通过条件或写入权限。已锁定目标按原范围核对。

本批若有 NS，必须先读[逐发射器核验](workflow/emitter-review.md)。`route` 与独播时的 `emitter_guide` 指向该页。要求逐个可见发射器四视图和时序证据、每层动作与材质槽回读。每个 NS 只用一张当前票，`pass` 还须保留整套单效的独立观察。主层、试做与交付时从当前资产重新读回，禁止只填 `bindings_ok` 代替。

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
load_state, run_folder = gate["load"], gate["folder"]
with begin_batch(run_dir, "main", target) as batch:
    # 下列制作和观察操作由现场工具实现。每次只处理当前项，读取返回后再决定下一步。
    state = load_state(run_folder(run_dir))
    if state.get("current_system"):
        while state.get("current_system"):
            state = work_view_and_submit_solo(state, batch)
            if state.get("last_result") == "unverified":
                break  # 暂停写入，恢复后按 status 在原批补验
    else:
        build_authorized_non_ns(batch)
```

claim 返回本批唯一编号 `batch`，writing 在进入时交出同一用途的编号。必须在实际回读文件顶层写入该编号，禁止改造旧记录。start 的 before 必须为本次独立基线，不得带旧编号。主层通过后没有新操作时，finish 沿用主层编号并提供保存重开后的独立回读。重开回读必须有独立文件和实际新证据，保留本次读取的时间或会话标识。禁止更名、复制、改写旧回读。修复必须用新编号。

异常会留下阻断状态。进程中断也不能自动取得第二次许可。必须在实际提交写入的进程中检查。进程无法读取工序目录时禁止提交，恢复目录访问后必须重新核实状态。禁止把主层、辅助层、验收包装成一次无条件运行的批次。定向保存属于写入，必须随获准的该批对象完成。重开核验必须只读。


## 批次与交付

提交 `main` 或 `finish` 时先核对回读文件的 `batch`。缺号或与当前批次不符时拒收，工序状态和序号保持原样。应找到本批实际回读重新提交。只有本批回读中的异常才触发相应阻断。

- `start` 核实基线、冲突和目标。`claim main` 或 `claim local` 后执行可回退的本批操作。同一专属对象内可按计划试验相关参数，保留起点和取舍依据。新增试验、结构调整或另起批次须先提交当前回读，按下述范围取得新许可。
- 有 NS 时，按[独播说明](workflow/solo.md)在同一批内逐个处理 `current_system`。只允许推进返回的当前项。`art_focus` 提示分工，`view_guide` 指向[四视口核验](scene.md#同一时刻看四个视口)。独播通过必须带 `space` 的方向、时刻、画面和实际观察。`submit` 提交 `step: solo`，通过才切换，试做未达预期用 `retry` 只重试当前，取证不足用 `unverified` 暂停。读返回的新 `ticket`，不要重新 claim。队列清空才可整体验证。合播牵动已过单效，在阶段提交前用 `revisit` 重验相关项。
- 整批艺术选择需再试时用 [iterate](workflow/iteration.md)，不必把正常探索登成故障。写入异常、越界或实际验收失败时走 [error / inspect / repair](workflow/records.md)，不能通过试做跳过问题。
- `main` 在主动作成立后提交。交叉试放的候选层可以保留、合并或撤下，按最新计划验收。确有新缺口时列 `extras` 和 `extra_plan` 再 `claim details`。合成后要返回主层，可提交 `iterate`。没有辅助项可直接 `finish` 并写 `no_more_changes: true`。local 在应做的独播通过后走 `finish`。
- `finish` 用真实保存重开回读和画面，核对变更、保护项、绑定、编译和控制入口。`sequence` 还要实际复播，`shot` 核对解码成片。按[对应记录](workflow/records.md)提交，`done` 只代表工序通过。禁止把未回放画面说成已实测。
