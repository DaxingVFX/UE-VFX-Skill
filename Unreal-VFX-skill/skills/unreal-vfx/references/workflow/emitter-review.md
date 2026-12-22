# 独显发射器，追到实际材质和每层运动

制作有 Niagara 的资产时使用。本页补充[整套 NS 独播](solo.md)，沿用当前系统与票据。Astra 自行取证、整理、判断，不向用户逐层索取参数或审批。只讨论时讲清要看什么，不开工。

沿[最早无法解释的动作](../motion-evidence.md#先找自己会漏掉的动作)复核。看见重复局部时，核对[同龄的个体与同一粒的连续变化](../particle-variation.md)。看不到预期差别，先确定最早在哪一步丢失，再回到相应输入。新证据直接记入原有观察、控制及真实画面，不能以开关已开代替结果。

## 先做三种对照

对关键材质动作，沿[实际实例](../material-motion.md#从已有实例推演)回查哪一路控制了哪处可见变化。先看是否随载体整体走，再看同一特征相对载体的位置或形状，最后查恢复其他层后是否仍有贡献。对照收益写入现有观察，有冲突时按相同输入重验。静区应有稳定依据，不要求把每层都做动。

1. **逐个看。** 回读当前系统的实际发射器和 Renderer，按[独显操作](../scene.md#逐个独显发射器)逐个独显有绘制的发射器。选本层最说明问题的时刻看透视、正面、俯视、正侧。动态层还要顺播，找出露头、最有表现力的一拍和最后的去向。先看到这一步，再决定保留、改动或重分。只提供数据的发射器看真实下游响应。
2. **放到一起看。** 例如前锋、背潮和飞白分别都清楚，合在一起却只见白块。保留受力方向，试着改交点、厚薄或到达时刻。不要让所有层都争第一眼。关键交接看相关发射器合开和去掉一层的差别。一个发射器内有多个 Renderer 或材质层时，必须沿真实绑定分别判断。无法安全拆开的控制可共用同一段顺播，说明能看清什么、哪里仍不能确认。
3. **复原再看。** 恢复全部原有绘制和驱动，重新按玩家视距独播整个 NS，另取原有 `views`、`space`。若单独看对、合看丢失，先查遮挡、排序、过曝和时差。只有整套 NS 通过才进入下一项。重复投放另查覆盖参数、时移和空间。最后按委托合播。

### 从合成反查分工

- **接手旧系统。** 核实真实发射数、渲染器一次画几条预排路径、哪些粒子共用年龄和去向。禁止按发射器名字、旧模板或 Renderer 类型预填粒子分类。若目标要独立惯性而实物只有一束路径共进退，回到分工修正，不能用 general 掩盖动作缺失。确实只需放射纹时按实际材质运动验证。
- **有明暗交接时。** 缩看同一拍的整体，再看交点。临时去掉一层，恢复后说明它为哪块形体补了什么，下面的暗部、过渡和留白能否继续看见。若合起来只剩重复亮边，先查素材和共用曲线，再查混合与遮挡。若近景尖刺抢走焦点，查尺寸分布、持续时间和局部留白。
- **有接触时。** 沿实际可见的外缘看一圈，特别是强光下方、背光处和遮挡物旁。在独显与合成中对比[交界与离面处](../guiyue.md#半透明层碰到场景时)。沿用原有记录位置和验收条件。证据无法支持的成因保留为推断。

## 制作时先锁定要验证的动作

- start 声明 `visual_layers` 且有 NS 时，另给同名 `layer_intents`，例如 `{"墨腹":"flow","飞白":"change"}`。多系统时，层名优先用“事件名/层名”定位到目标 NS，也可按需给 `layer_systems` 指明层名对应的 NS 资产路径。实际绘制层必须逐项对上，可以同一发射器负责多层。其他可见层在 Renderer 清单中据实列全。无意创造多个层时仍沿用原来的范围判断。授权内重排层次用 [adjust](iteration.md)，保留锁定项。
- `sweep` 的 `sweep_intent` 默认 `flow`。原位显露明确填 `reveal`，两者都有用 `hybrid`。SQ 各投放可统一填字符串，或按全部 `sweep_cues` 填对象，例如 `{"A1":"flow","B1":"reveal"}`。新增单程投放在 main 同理给 `extra_sweep_intent`。单程主笔在下方实际层上标 `stroke: true`，只看伴层位移不得算主笔流过。禁止把要求流过的笔画在验收时改报为原位擦亮。混合时两部分都要核实。独显检查层内动作，finish 仍逐投放核 `sweep_check`。

## 回读实际绘制清单

每次 `solo: pass` 的独立 proof、`main / iterate / finish` 的实际回读都在 `systems[NS路径]` 的编译和堆栈字段旁加 `emitters`，按稳定的真实发射器 ID 逐一列出。这里只放稳定的来源和入口，易变的运行期实例名、现场时刻与原始证据应保存在 proof 其他字段，以免重开时误报差异。非 local 在 proof 顶层保留 `emitter_roles[NS路径]`，把职责映射到清单中的 ID。发射器职责不能代替实测清单。示例只展示 `emitters` 内部。

```json
{
  "E_Ink": {
    "particles": "general",
    "renderers": {
      "Mesh0": {
        "kind": "mesh",
        "override": true,
        "slots": {
          "0:0": {
            "mesh": "/Game/FX/SM_Arc.SM_Arc",
            "expected": "/Game/FX/MI_Ink.MI_Ink",
            "source": "override",
            "bound": "/Game/FX/MI_Ink.MI_Ink",
            "effective": "/Game/FX/MI_Ink.MI_Ink"
          }
        },
        "layers": {
          "墨腹": { "slot": "0:0", "mode": "flow", "stroke": true, "control": "粒龄曲线经实际绑定给主图 U 偏移" }
        }
      }
    }
  },
  "E_Fleck": {
    "particles": "detach",
    "renderers": {
      "Sprite0": {
        "kind": "sprite", "material": "/Game/FX/MI_Fleck.MI_Fleck",
        "layers": { "飞白": { "mode": "change", "control": "粒龄推动裂口阈值，溶解 UV 沿羽缝滑动" } }
      }
    }
  }
}
```

- **网格**按[逐槽重载](../niagara.md#网格渲染器逐槽重载)回读。`slots` 的键是实际“网格索引:材质槽索引”，不是发射器顺序。核对 LOD 实际区段。`expected` 是目标 MI，`bound` 是解析后的重载供值，`effective` 是实际绘制反查的来源 MI。三个完整资产路径必须相符。运行期动态实例向上追溯，留存实际实例、组件和父链。有效的显式重载填 `source: override`，用户参数实际生效填 `source: user` 并加 `parameter` 写组件和参数名。重载未启用、槽空、回退模型槽、材质错误均不得通过。只准改数值而缺重载时说明阻碍，禁止擅改共享模型或越权换绑。
- **其他绘制**的 `kind` 用 `sprite / ribbon` 并记实际 `material`。灯光等其他类型用 `other`，给出 `driver`。只有数据的发射器填 `{"renderers":{},"downstream":"接收方及如何响应"}`，不能用来略过可见层。`layers` 按本次真实绘制拆，每层写 `mode / control`，网格每层另写对应 `slot`。每个实际使用的重载槽都要有层核验。

主形依赖朝向或空间分布时，在原有观察里交代影响判断的绑定，例如 Sprite 的 Facing Mode、Alignment、实际供值与关键视差。检查单张固定面、逐视口转向的面和多中心粒子群的区别。对应的原生模块与材质纹样分开核对，用[同相位视图](../scene.md#同一时刻看四个视口)检查高度，用连续播放检查运动。这里不新增统一表单，也不限定 Renderer 种类。
- `particles` 选 `general` 常规、`free` 自由细粒、`attached` 主动贴附的细粒、`detach` 有明确脱离点的粒子。后三者必须给出下文的运动试验。真正脱离要按原规则登记 `detach` 与 `fx-breakup`，核实 `origin_source`。详见[细粒运动](../niagara.md#让细小粒子拥有自己的运动)和[异形图集](../texture-authoring.md#为异形小粒子画图集)。

## 独显时的画面和判断

每次 `solo: pass` 的 proof 顶层另给 `emitter_review`。键与当次 `emitters` 完全一致。下面只展示其中一项。名称、画面、通道和观察必须来自当前批次的真实采集。

```json
{
  "E_Ink": {
    "isolated": true, "restored": true, "playback": "continuous",
    "views": ["ink-only.mov"],
    "perspective": "顺播 30 fps 从 0 计，正常距离先读到墨锋，弧顶未被过曝吞掉",
    "trace": [[2,"ink-only.mov","前一格空，墨尖从弧根露出"],[16,"ink-only.mov","末端断成细丝，下一格退出"]],
    "space": {
      "mode": "quad", "panels": ["perspective","front","top","side"],
      "basis": "正向 +X，侧面沿 Y，俯看沿负 Z", "at": "触发后 0.18 秒过弧顶",
      "frame": "ink-only.mov", "restored": true,
      "findings": {"front":"尖端露白","top":"沿弧前进","side":"弧面掠过中心上方"}
    },
    "layers": {
      "Mesh0": {
        "墨腹": {
          "mode":"flow", "times":[0.10,0.24], "reference":"同一弧面的弧顶",
          "before":"位于弧顶左侧", "after":"越过弧顶滑向末段",
          "landmark":"分叉的飞白缺口", "relative":true,
          "result":"墨迹跟随笔锋穿过弧顶，尾端收尽"
        }
      }
    }
  }
}
```

- 动态可见发射器必须按[帧号与画面](visual-check.md)给出独显 `trace`。一个发射器有多个错时绘制时查全各段，保留每层原有验证。数据源只核下游，静态任务里实际会动的发射器仍要留时刻。
- 仅在确认独显和恢复后填两个 true。`views / space` 按[原取证规则](solo.md)提供。每个发射器独立采集。只有一个可见发射器且独立复采恰好同画面时，用不同原始文件，另写 `recapture` 说明采集标识与条件。可用同一份四格录像同时证明这个发射器的空间与时间，禁止拿整套 NS 画面、别的发射器或不同方向的截帧冒充自己的顺播。实际有纹理变化或细粒自由运动，即使只校正一个静态参数，也要实播。纯静态可填 `playback: static`。只能分次复看时按 `sequential` 说明原因并对齐。只有数据时改填 `{"response":"具体下游与实测响应"}`。
- `layers` 先按 Renderer 再按该 Renderer 的层名列全，逐项给一致的 `mode` 和实际结论 `result`。结合[逐层运动](../material-motion.md#逐层证明纹理怎样运动)作判断。动态材质还须写同一次顺播的 `times` 两个递增秒数、载体参照 `reference` 与可区分的 `before / after`。时间自选，不能把开关后变暗当成纹理运动。
- `flow` 写移动的同一主纹特征 `landmark` 和已确认相对载体运动的 `relative: true`。`reveal` 写固定特征与边界去向 `fixed`。`hybrid` 两者都写。`change` 写 `signal` 说明哪一路遮罩、次纹、扰动、溶解或其他输出如何变化。`steady` 留稳和 `geometry` 只随载体运动写 `reason` 说明画面依据，可省两时刻。不要给每层强配同一种做法。
- 小粒子与离体实测写在该发射器的 `particle_test`。例如 `{"form":"原创短梭图集，Sprite 出生选格","spawn":"翻卷处取一次位置和向外初速","source_test":"源向右急转，旧点仍沿原切线飞","tail":"停发后残点减速拉短","follows":false}`。仅有意贴附填 true。比较转向、停发和旧点余生，不靠单一开关判断。
- 当前项未达到画面意图用 `retry`，取不到可信画面用 `unverified`，实际绑定或写入异常按原[排查](records.md)处理。重新独显后更新回读。main 和重开后的 finish 都要从实际资产重读清单，与已通过的职责、重载及各层输入一致。调整了共享输入时重验所有受影响的系统。禁止用旧文件回填。脚本不读取 UE 像素，不会自动发现漏报的发射器或替代美术判断。
