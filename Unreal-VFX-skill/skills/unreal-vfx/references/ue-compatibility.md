# UE 编辑器操作与写入核对

## 每批开始前

1. 必须核实当前编辑器、版本、真实工程、地图、目标资产与工作范围。存在多个编辑器且无法匹配目标时禁止写入。不得另开进程写同一资产。
2. 必须先核对已连接的原生编辑器工具。官方 MCP 只列出发现工具时，使用 list_toolsets、describe_toolsets 或 describe_tools 查当前定义。必须检查名称、输入结构、枚举、目标类型与实际可写能力。不得依据版本号或工具名推断支持。
3. 新建和修改必须分开。必须记录操作前的模块、阶段、输入、绑定、引用与未保存项。名称重复时必须取得唯一引用。禁止使用找不到就创建的查询函数。禁止通过删除、重建、全量保存探测接口。
4. 写入脚本必须在首次副作用之前取得[当前阶段许可](workflow-gate.md)。必须检查导入代码、默认参数和批量循环是否会提前创建、清空、覆盖或保存对象。只允许编辑器自动化，不得形成运行时依赖。

## Niagara

- 必须先读系统、发射器、脚本阶段、模块、输入路径与 Renderer 索引，再修改明确存在的目标。查不到时必须重读真实堆栈，核对阶段与重名后缀。计划未明确新建时禁止自动补建。
- 新建时必须显式指定阶段，回读引擎实际分配的名称和引用后再写输入。禁止假定显示名、脚本资源名和模块实例名一致。
- 写入后必须比对发射器数量、模块顺序、输入类型、动态绑定、Renderer、材质和计划外变动。必须等编译结束，分别核对 GetSystemCompileState 与 GetStackIssues。编译过期、尚未完成、存在错误、缺少任何一项或堆栈依赖未满足均不得放行。警告必须逐项核实影响，影响目标时判失败。
- 同一版本内也必须按当前参数表调用。以下名称用于定位旧脚本的迁移点。

| 工具 | 旧脚本参数 | UE 5.9.0 CL 61469031 参数 |
| --- | --- | --- |
| SetEmitterData | emitter | emitterRef |
| RemoveEmitter | emitterToRemove | emitterRef |
| SetRendererData | renderer | rendererRef |
| RemoveRenderer | rendererToRemove | rendererRef |
| RemoveModule | moduleToRemove | moduleRef |

## 材质与镜头

- 必须使用当前父级实际读取的输入。不得照搬 V1 Card 动态参数、固定 sRGB 设置或表达式示例。遮罩信号必须同时核实贴图编码和实际采样器。
- 先读序列已有生成对象、组件和轨道，只能补建已规划且确实缺失的部分。必须区分显示帧、内部刻度、对象存在区间与模拟区间。禁止从接口存在推断已绑定或可播放。重开对比必须保留绑定、轨道、片段和通道的层级。出现重名必须分开列出，禁止去掉序号后只用通道名称作为字典键。对比前后必须核对总条目数和唯一性，存在合并或歧义时不得报告只有一处改动。

## 失败判定和恢复

| 触发条件 | 必须执行 | 禁止放行的状态 |
| --- | --- | --- |
| 写入报错、超时、调用中断、返回不明确 | 冻结当前批次，重读原对象、堆栈、引用、修改包与保存结果，和操作前逐项对照 | 不能确认哪些操作已经生效 |
| 出现计划外对象或输入 | 核实唯一归属，保留可回退版本，只撤销本批已确认的误改，再核对原对象与相邻项 | 无法唯一定位、仍有差异或涉及他人未保存修改 |
| 保存失败、重开不一致、缺少画面 | 保存现有证据，记录阻断与恢复条件，恢复后重新验收受影响项 | 只有内存值、编译状态或历史预览 |
| 工具不支持要求的操作 | 记录缺失的操作与返回值，停止依赖该操作的制作 | 未取得符合原验收标准的结果 |

[Unreal MCP](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor) · [Niagara 与镜头](https://dev.epicgames.com/documentation/unreal-engine/production-considerations) · [生命周期](https://dev.epicgames.com/documentation/unreal-engine/controlling-your-niagara-systems) · [资产重定向](https://dev.epicgames.com/documentation/unreal-engine/asset-redirectors-in-unreal-engine)
