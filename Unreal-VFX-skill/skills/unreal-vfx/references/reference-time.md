# 把原片时刻对到 Sequencer

当原片帧间隔不均匀、峰值很短或交付帧率变化时，可用 [map_reference_time.py](../scripts/map_reference_time.py) 排查节奏偏差。工具只读本地 JSON，向标准输出写一份对照表。它不会打开 UE、写键、改速、补帧或调整镜头。已有可靠的时间对照时可直接沿用。

## 用法

从原片取得 [inspect_shot.py](../scripts/inspect_shot.py) 的报告，或提供同格式的 `time_base` 和 `pts`。前者是每个时间戳单位对应秒数的分子、分母，后者是完整的整数时间戳列表。保留原片顺序和非零起点，遇重复或倒退先查解码。原片平均帧率不参与换算。

在 `skills/unreal-vfx` 目录运行下列示例，将报告路径、SQ 每秒 tick 数和交付帧率换成本次实值。后两项支持正整数及分数，如 `30000/1001`。SQ 使用 Tick Resolution，不要误填 Display Rate。

```text
python -B scripts/map_reference_time.py ../../work/reference.json --tick-rate 24000 --fps 30
```

默认把原片第 0 帧对到 SQ tick 0。若已知实测同步点，可追加 `--anchor 242 0`，把从零计的 F242 对到 SQ tick 0。同步点只平移时间轴，保留前段负值和全部原帧。输出帧网格以 SQ tick 0 为第 0 帧，含片头偏移、裁切或重编号时另核交付起始帧。

## 读表

- `rows` 每个源帧一行。`source_frame / pts / source_ms` 是原片零基帧号、时间戳及其毫秒值。`delta_ms` 是相对同步点的时间差。`duration_ms` 取下一帧的起始时间减当前帧起始时间，末帧未知，留作 `null`。
- `sq_tick` 和 `output_frame` 分别按同一原始时刻就近取整，恰在中点时取较晚一格。`tick_error_ms` 与 `error_ms` 分别是取整后的时刻减理想时刻，正值表示偏晚。用有理数计算，毫秒显示保留至多六位小数。
- `warnings` 提醒复看风险，`warning_counts` 按受影响源帧计数。`shared_tick` 或 `shared_frame` 表示多个源帧落到同一格。`tick_changes_frame` 表示先取整到 SQ tick 再找输出帧会改变结果。
- `short_interval` 表示间隔短于一格输出时间。`no_output_sample` 表示从本帧起始到下一帧起始（不含后者）之间没有输出帧起点。即使最近输出帧不同，也可能遇到这一情况。这里只按帧起点估算，实际快门与子帧采样还要看成片。

例如原片 F242 至 F245 分别位于 4.868、4.896、4.935 和 4.963 秒。按上面的同步点与速率，F245 距 F242 为 95 毫秒，对应 tick 2280。最近的输出帧是第 3 帧，晚 5 毫秒。F244 到 F245 之间没有 30 fps 的输出帧起点。如果这一段刚好有短闪，应回看前后原帧与实际渲染，确认亮度峰和交接是否可辨。

警告只提示采样风险，不判断画面内容。它不能代替[按参考逐帧观察](reference-match.md)、主镜头原速复核或最终交付的独立解码验收。
