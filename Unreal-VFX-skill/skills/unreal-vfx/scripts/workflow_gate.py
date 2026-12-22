"""Local progress checks for unreal-vfx. No Unreal calls, subprocesses or network access."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import uuid

class Stop(RuntimeError):
    pass

def need(ok, message):
    if not ok:
        raise Stop(message)

def word(value, label):
    need(isinstance(value, str) and value.strip().casefold() not in {
        "", "ok", "yes", "true", "pass", "n/a", "todo", "done", "已完成", "已检查", "通过", "待填", "..."
    } and not re.fullmatch(r"[【<].*[】>]", value.strip()), "缺少实际内容 " + label)
    need(not re.search(r"(?:本次交付对象的唯一标识|/NS_Example\b|实际时间来源|本次目标$|^示例$|^首条指令的真实来源$|^本次授权来源$|^主动作可观察的成功条件$|^实际工程和可写范围$|^实际输入$|^实际分量$|^制作用途$|在这里填)",value),"请替换示例内容 "+label)
    return value.strip()

def dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))

def digest(x):
    return hashlib.sha256(dump(x).encode("utf8")).hexdigest()

def obj(x, label):
    need(isinstance(x, dict) and bool(x), label+" 缺失或为空")
    return x

def read_file(p):
    need(0 < p.stat().st_size <= 32*1024*1024, "记录须为非空的本地 JSON，最大 32 MiB")
    return obj(json.loads(p.read_text("utf-8-sig")), p.name)

def folder(path):
    root = Path(path).resolve(strict=True)
    need(root.is_dir(), "工序目录不存在")
    package = Path(__file__).resolve().parents[1]
    need(package != root and package not in root.parents, "工序目录不得放在 Skill 内")
    need(not any(x.casefold() == "content" for x in root.parts), "工序目录不得放在 Content 内")
    return root

def data_path(root, name):
    name = word(name, "文件名")
    p = root / name
    need(not Path(name).is_absolute() and not Path(name).drive and ".." not in Path(name).parts,
         "证据须在本次工序目录中")
    need(p.resolve() == p and root in p.parents and p.is_file() and not p.name.startswith(".gate-"),
         "证据缺失或路径不属于本次工序目录 "+name)
    return p

def fingerprint(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def load(root):
    state = {"phase":"start","seq":0,"previous":""}
    for i,p in enumerate(sorted(root.glob(".gate-*.json")),1):
        need(p.name == ".gate-%05d.json" % i and p.resolve() == p, "工序记录顺序异常")
        row = read_file(p)
        chk = row.pop("checksum", None)
        need(row.get("seq") == i and row.get("previous") == state["previous"] and digest(row)==chk,
             "工序记录不完整或已改动")
        for name,sha in row.get("proofs",{}).items():
            need(fingerprint(data_path(root,name)) == sha, "已采用的证据被替换 "+name)
        state = dict(row, previous=chk)
    if state["seq"]:
        need(state["plan"]["hashes"]==rule_hashes(state["plan"]),"制作期间规范或检查工具变化，停止使用旧许可")
    return state

def commit(root, state, event, phase, proofs=None, **fields):
    seq = state["seq"] + 1
    row = dict(seq=seq, previous=state["previous"], plan=state["plan"], task=state.get("task"),
               phase=phase, event=event, proofs=proofs or {}, batch=state.get('batch'))
    row.update(fields)
    if "solo" in state:
        row["solo"]=state["solo"]
        if phase=="review" and row["solo"]["pending"]:
            row.update(current_system=row["solo"]["pending"][0],ticket=row["solo"]["ticket"])
    chk = digest(row)
    path = root / (".gate-%05d.json" % seq)
    need(path.resolve()==path, "记录路径异常")
    with path.open("x",encoding="utf8",newline="\n") as fp:
        fp.write(dump(dict(row,checksum=chk))+"\n")
    return dict(phase=phase, task=row.get("task"), seq=seq, target=row["plan"]["target"],
                batch=row.get("batch"), **solo_status(row))

def solo_status(state):
    q=state.get("solo")
    if not q:return {}
    needs_finish=state.get("phase")=="details" and not state["plan"].get("extras")
    if state.get("phase")!="review" and not needs_finish:return {}
    ns=state.get("current_system")
    if not ns and state["plan"]["motion"]!=["static"]:
        stage="finish" if needs_finish or state["task"]!="main" else "main"
        guide=dict(stage=stage,guide="workflow/visual-check",
                   hint="先独立看合成，留首读，再揭示实现。逐项对时查最早偏差、末端去向与同拍遮挡。缺失、太弱、误判或取证不足不能放行。")
        if not q.get("repair"):
            guide["trial"]=trial_advice(state["plan"],stage)
        if state["plan"].get("prior_trial"):guide["compare_to"]=state["plan"]["prior_trial"]
        if needs_finish:return {"visual_check":guide}
    elif needs_finish:return {}
    result=dict(current_system=ns,ticket=state.get("ticket"),
                remaining=len(q["pending"]),solo_passed=q["passed"],last_result=q.get("result"))
    if not ns and state["plan"]["motion"]!=["static"]:result["visual_check"]=guide
    if ns:
        if ns in q.get("prior_try",{}):result["compare_to"]=q["prior_try"][ns]
        result["art_focus"]=art_focus(state["plan"],ns,q)
        result["view_guide"]="scene"
        result["emitter_guide"]="workflow/emitter-review"
        result["view_hint"]="逐个独显可见发射器，四视口与顺播核层内变化、重载槽及细粒去向。先核朝向与粒子分布，侧薄或多视图相似都不能单独判定厚度。恢复整套 NS 后另验 space。通过须附 emitters 和 emitter_review。"
    return result

def transition_advice(plan, retry=False, sweep=False):
    """Optional art direction. Never add a specialty, a write target or a pass condition."""
    if plan["material"]=="none" or "static" in plan["motion"]:
        return {}
    chosen="fx-dissolve" in plan["specialties"]
    modes=set(plan.get("sources",[plan["approach"]]))
    limited=plan["scope"]=="local" or not modes.intersection({"creative","named","sketch"})
    if limited:
        if not chosen:return {}
        intent="verify"
        hint="只核指定变化与已有接线。若退后回亮，分开查阈值、溶解 UV 和发光边。"
    elif "loop" in plan["motion"] and not chosen:
        return {}
    else:
        intent="open" if plan["approach"] in ("creative","named") else "unlocked"
        hint="只在未定处构思。" if intent=="unlocked" else ""
        if sweep:hint+="先分清主纹流过与固定显露。"
        if retry:
            hint+="按疑点关次纹或只冻结溶解 UV，保留阈值推进。原速比主形、断口与回亮。"
        else:
            hint+="半显和半退各剩什么？内部太平可试主图乘次纹，破口太死可让溶解图独立流动，另调阈值。"
        if plan.get("single_layer_reason"):hint+="保留指定单层。"
        if "loop" in plan["motion"]:hint+="保留持续段，复查循环接缝。"
        hint+="按可见贡献取舍。"
    return {"transition":dict(intent=intent,guide="fx-dissolve",mix_guide="material-motion",hint=hint)}

def choice_advice(plan,stage,ns=None):
    """Point to a meaningful difference and the last real take. Never grant rights or rate pixels."""
    source=list(plan.get("sources",[plan["approach"]]))
    prompts={
        "sketch":"同一画稿姿态，比较怎样进入和退出还能保住主形与留白。",
        "reference":"两种实现对同一段原片，哪一拍能分清来源和去向？不改原定动作。",
        "standard":"保住指定方法，比较其允许变化的部分。",
        "creative":"同一意图可由主体、受影响者或两者交接表现。找能改变第一眼的做法。",
        "named":"从名称的核心体验推导不同表达，回到使用场景判断。"}
    result=dict(guide="technique-choice",sources=source,goal=plan["goal"],
                basis=[prompts[s] for s in source],optional=list(plan.get("optional",[])),
                compare="在许可内先试能改变成品的实现差异。只换数值不能证明换了一种驱动。")
    checks=[]
    motion=set(plan["motion"])
    if "surface" in motion or "sweep" in motion:
        checks.append("选同一缺口，比较形体、相对取样或有序显露，原定意图保持。")
    if "anchor" in motion or "detach" in motion:
        checks.append("看转向或停供。对照随源、历史或释放后独立运动的去向。")
    if "model" in motion or "swarm" in motion:
        checks.append("锁定已确认的主体做法，比较动作由个体、群体或触发时差承担的效果。")
    if "loop" in motion:
        checks.append("复核跨界、停发和重触发。区分局部生命周期和全局节奏。")
    if checks:result["discriminators"]=checks
    if ns is not None:result["system"]=ns
    if stage=="route":
        result["action"]="定素材前指出首选在哪个使用条件可能输。有竞争力的替代实现要列入可回退试做。"
    elif stage=="solo":
        result["action"]="需要画面裁定时，实际做出替代方案。当前系统互斥试放，取同机位同触发的片段。"
    elif stage=="retry":
        result["action"]="对照最近试做。要回选早版，恢复实际输入并重采。两版都偏，查共用假设。"
    elif stage=="revisit":
        result["action"]="先隔离合成和投放影响，重验受影响的每一处。"
    else:
        result["action"]="以目标视距原速合成择优。核对保留项和交接，组合必须与较好单版再比。"
    return result

def material_focus(plan,stage,ns=None):
    """Suggest a local falsifiable control test, never a capability or permission."""
    if plan["material"]=="none":
        return None
    local=plan["scope"]=="local"
    still="static" in plan["motion"]
    guide="guiyue" if plan["material"]=="guiyue" else "material-motion"
    item=dict(parent_guide=guide,protect=plan["keep"],stage=stage)
    if local:
        return dict(item,scope="local",inputs=list(plan.get("primary",[]))+list(plan.get("optional",[])),
                    action="只看原许可输入和保护处，核对实际响应。不得改接线、开关或新增未授权项。")
    if still:
        return dict(item,scope="still",action="同机位定格看识别轮廓与内纹的关系，核实可见贡献。不添加动画。")
    probes={
        "flow":"固定载体看同一识别点相对移动，再分辨内纹和轮廓。",
        "reveal":"跟踪固定图案和移动的露出边，检查主图是否被意外带走。",
        "hybrid":"区分移动纹样与固定显露。固定一路再恢复，核对两者是否误用同一坐标或时间。",
        "change":"先定位改变的是取样、阈值、遮罩、颜色还是位移。分开验证位置和强度。",
        "steady":"保住静区，观察其他输入是否把它带动。",
        "geometry":"先查真实位置与投影，保持随载体的设计，不强加纹理流动。"}
    layers={name:mode for name,mode in plan.get("layer_intents",{}).items()
            if ns is None or plan.get("layer_systems",{}).get(name)==ns}
    if ns is not None:item["system"]=ns
    item.update(scope="design",guide="material-study" if needs_material_motion(plan) else "material-motion",layers=layers,
                tests={m:probes[m] for m in dict.fromkeys(layers.values()) if m in probes})
    if stage=="route":
        item["action"]="在选素材前核实同一实例中形状、范围、独立取样和时间由谁控制。找出最有用的组合及可能的冲突。"
    elif stage=="solo":
        item["action"]="从实际 Renderer 和槽位核到生效输入。固定参照，试有价值的单项与配合，回原速看收益。"
    elif stage=="retry":
        item["action"]="只改一路是否生效？合用后哪里变了？先排共享分量和后写覆盖，保住静区。"
    elif stage=="revisit":
        item["action"]="独显成立但合成读不到时，先隔离遮挡、亮度和时机，再决定是否改实例。"
    else:
        item["action"]="先盲看成品，再看最亮、最拥挤的交接处是否仍能辨认保护特征。数值没有溢出也可能丢失反差。"
    return item

def needs_material_motion(plan):
    if plan["material"]=="none" or plan["scope"]=="local" or "static" in plan["motion"]:
        return False
    return bool(set(plan["motion"]) & {"surface","sweep"} or
                set(plan.get("layer_intents",{}).values()) & {"flow","reveal","hybrid","change"})

def trial_advice(plan,stage,ns=None):
    """Read-only cues from plan structure. No inferred authorization or visual verdict."""
    mode=plan["approach"]
    motion=set(plan["motion"])
    advice={"stage":stage,"hold":plan["keep"],"check":plan["criterion"]}

    internal=material_focus(plan,stage,ns)
    if internal:advice["inside"]=internal
    if plan["scope"]=="local":
        return dict(advice,method="local",guide="workflow/iteration",
                    next="只核限定输入及影响。先复现差距，再在获准范围试调。牵涉未授权结构只说明。")
    if "static" in motion:
        return dict(advice,method="still",guide="core/layers",
                    next="定格区分轮廓、明度和留白。只试一处能在目标视距改变读法的输入，不添加动画。")
    basis={
        "reference":"只保留最明显的动作，哪个原片变化还解释不了？用同一地标找最早偏差。",
        "mixed":"分别找出原片实证、静态约束和开放部分。只在开放部分改变假设。",
        "standard":"按指定做法看哪一处没有达到目标。先核画法适用的条件。",
        "sketch":"守住画稿的空隙和层次。换一种受力方向，哪种过渡仍能回到这张图？",
    }.get(mode,"从用途推演一个可见后果。移除产生它的条件，若设计完全不变，先查是否只套了惯例。")
    advice["choice"]=choice_advice(plan,stage,ns)

    advice.update(method=mode,guide="motion-evidence",predict=basis)
    if stage=="route":
        advice["next"]="将最影响读法的一处分歧落到已有计划。取得本批许可后先做能区分解释的片段，回镜头核对。"
    elif stage=="solo":
        advice["next"]="独显中找同一局部最先偏离预期的一拍。检查实际输入、覆盖和绑定，恢复全层看是否被遮住。"
    elif stage in ("retry","revisit"):
        advice["next"]=("合成才出错，先隔离重叠、投放和时间区间。" if stage=="revisit"
                        else "先同帧看上轮试改改变了什么。无可见收益时撤回并换解释。")
    else:
        advice["next"]="先记成品第一眼。对照原意寻找漏掉的动作与副作用。仍有关键偏差就定位并复验，别用参数代替。"
        advice["measure"]="trace-regions"
    if ns:
        cues=list(plan.get("layout",{}).get(ns,{}).get("cues",{}))
        if len(cues)>1:
            advice["repeat_cues"]=cues
            advice["transfer"]="复用同一控制时逐次比较投影、遮挡和头尾。只在同样条件下复用修正。"
    if "loop" in motion:
        advice["boundary"]="分清持续、停发、重触发和跨界。先查是谁在重置时间。"
    if plan.get("systems") or plan.get("additional_systems"):
        advice["if_grouped"]="particle-variation"
    if plan.get("single_layer_reason"):
        advice["single_layer_reason"]=plan["single_layer_reason"]
    return advice

def art_focus(plan,ns,queue):
    """Offer a short prompt from the active design, without adding required evidence."""
    if queue.get("result")=="unverified":
        return dict(guide="workflow/solo",hint="先恢复可信的独播画面，别根据取样异常改效果。")
    if queue.get("repair") or plan["scope"]=="local":
        return dict(guide="workflow/records",hint="保留已成立的设计。只在限定范围复核目标输入与相关画面。")
    layout=plan.get("layout",{}).get(ns,{})
    focus=dict(event=layout.get("event"),roles=list(layout.get("roles",[])),guide="ns-layout")
    stage=queue.get("result")
    focus["trial"]=trial_advice(plan,stage if stage in ("retry","revisit") else "solo",ns)
    if queue.get("result") in ("retry", "revisit"):
        focus["review"] = {
            "guide": "workflow/iteration",
            "hint": "先不看参数，找主镜头里最影响观感的差距。按同条件比较改前改后，保留更好的版本。疑点明确时可按授权查证公开技法，禁止外传项目资料。"
        }
    if plan["motion"]==["static"]:
        focus["hint"]="定格看各层如何留出轮廓、虚实和空隙，保留静态意图。"
        return focus
    hint=("对齐指定动作与保留项。" if plan["approach"] not in ("creative","named")
          else "从题材自己找最有表现力的一拍。")
    if queue.get("result")=="revisit":
        hint+="先分辨是投放遮挡还是单效内部交接。"
    focus["guide_motion"]="motion-evidence"
    hint+="正反查每层首末可见帧，追到下一层或退净。急转时新生点贴哪条边，旧粒还跟谁？按预测试做，反例成立就改分工。"
    if plan["material"]!="none":
        focus["material_guide"]="material-motion"
        hint+="定格看形，顺播辨别粒子与材质的相对变化。哪些纹理该动，哪里要稳？"
    sweep=[c for c in layout.get("cues",{}) if c in plan.get("sweep_cues",[])]
    if sweep:
        focus["sweep_cues"]=sweep
    focus.update(transition_advice(plan, retry=queue.get("result")=="retry",
                                    sweep=bool(sweep) or ("sweep" in plan["motion"] and not plan.get("sweep_cues"))))
    focus["hint"]=hint
    return focus

def match(state, target):
    need(state.get("plan",{}).get("target") == word(target, "target"), "目标不符或没有开始记录")

def require(run, phase, target):
    state = load(folder(run))
    match(state,target)
    need(state["phase"] == phase, "需要 "+phase+"，当前为 "+state["phase"])
    return state

def claim(run, phase, target):
    need(phase in ("main","details","local","repair"), "未知写入阶段")
    root = folder(run)
    state = require(root,phase,target)
    if phase=="details":
        need(state["plan"].get("extras"),"主层未确认辅助需求，禁止增加辅助层")
    task = state["task"] if phase == "repair" else phase
    p=state["plan"]
    systems=list(p["systems"])
    if task=="details":systems+=p.get("additional_systems",[])
    prior=state.get("solo",{})
    state["solo"]=dict(order=systems,pending=systems[:],passed=[],seen=prior.get("seen",{}),
                       ticket=uuid.uuid4().hex if systems else None,repair=phase=="repair")
    if "view_capture_ids" in prior:state["solo"]["view_capture_ids"]=prior["view_capture_ids"]
    if phase=="repair" and prior.get("prior_try"):state["solo"]["prior_try"]=prior["prior_try"]
    return commit(root,state,"claim:"+phase,"review",task=task,batch=uuid.uuid4().hex)

@contextmanager
def writing(run, phase, target):
    """Wrap one actual write batch. Acquire before its first side effect."""
    permit=claim(run,phase,target)
    try:
        yield permit["batch"]
    except BaseException as exc:
        root = folder(run)
        state = load(root)
        if state["phase"] == "review":
            commit(root,state,"exception:"+type(exc).__name__,"blocked")
        raise

def unique_names(x, label):
    need(isinstance(x,list),label+" 应为列表")
    names = [word(n,label) for n in x]
    need(len(names)==len(set(names)),label+" 有重复项")
    return names

CATALOG = {
    "element-light": "光与能量",
    "element-fire": "火焰与余烬",
    "element-water": "水与液体",
    "element-electric": "电弧与放电",
    "element-ice": "冰与晶体",
    "element-air": "风、烟与雾",
    "element-solid": "岩土与实体碎块",
    "element-shape": "图形与其他明确形态",
    "fx-healing-zone": "范围、法阵与治疗",
    "fx-charge": "聚合与蓄力",
    "fx-flight": "飞行与路径位移",
    "fx-trail": "拖尾与弧带",
    "fx-beam": "持续连接与光束",
    "fx-orbit": "环绕与旋转",
    "fx-portal": "开口、驻留与闭合",
    "fx-impact": "命中、闪光与爆发",
    "fx-wave": "波前、涟漪与推进",
    "fx-loop": "持续与循环",
    "fx-breakup": "破碎与离体",
    "fx-dissolve": "渐隐、侵蚀与显露",
    "fx-form": "定形、局部变化与静态校正",
}

def select_specialties(raw, motion):
    chosen = obj(raw, "元素与动作专项 specialties")
    for name, signal in chosen.items():
        need(name in CATALOG, "未知专项 " + name + "，用 catalog 查表")
        word(signal, name + " 可观察的识别依据")
    for prefix in ("element-", "fx-"):
        need(any(name.startswith(prefix) for name in chosen), "缺少一类专项 " + prefix)
    for kind, name in (("loop", "fx-loop"), ("detach", "fx-breakup")):
        need((kind in motion) == (name in chosen), "动作类型与专项必须同时声明 " + kind + " / " + name)
    return {k:v.strip() for k,v in chosen.items()}

def trace_samples(row, views, evidence, movies, label, shot=None, index=None):
    """Match observations to actual stage media, without inferring intent from the pixels."""
    trace=row.get("trace")
    single=shot and shot["range"][0]==shot["range"][1]
    need(isinstance(trace,list) and len(trace)>=(1 if single else 2),
         label+" 缺少动态 trace，按时间列出 [帧号,画面,当时所见]，单帧闪看相邻帧")
    if index is None:index={}
    samples={}
    stills={}
    observations=set()
    for entry in trace:
        need(isinstance(entry,list) and len(entry)==3,label+" trace 每项须为 [帧号,画面,当时所见]")
        frame,name,seen=entry
        need(type(frame) is int and (not samples or frame>next(reversed(samples))),label+" 帧号必须递增且不重复")
        name=word(name,label+" 画面")
        need(name in views and name in evidence,label+" trace 必须引用本阶段同一组 views")
        sha=evidence[name]
        if sha not in movies:
            need(name not in stills,label+" 同一张静帧不能充当不同时刻")
            old=index.setdefault(sha,{})
            need(name not in old or old[name]==frame,label+" 同一静帧不能标为两个帧号")
            if frame not in old.values() and old:
                word(row.get("repeat"),label+" 不同帧图像相同，须给出独立采集及同图原因 repeat")
            old[name]=frame
            stills[name]=sha
        samples[frame]=name
        observations.add(word(seen,label+" 实际所见"))
    if shot:
        need(list(samples)==row.get("frames"),label+" trace 与成片 frames 必须逐帧对应")
        need(set(samples.values())=={row["view"]},label+" 必须逐项指向本次解码成片")
    if not single:
        need(len(stills)<len(samples) or len(set(stills.values()))>=2,
             label+" 只有同一张图或改名副本，无法核实变化")
        need(len(observations)>=2,label+" 必须分辨前后所见，稳定部分可追踪邻接动作")
    if "view" in row:need(row["view"] in samples.values(),label+" 主证据 view 须在 trace 内")
    return samples


def check_specialties(plan, event, evidence=None, movies=None):
    if not plan["specialties"]:
        need(event.get("specialties",{})=={}, "新增专项请先更新计划")
        return
    rows = obj(event.get("specialties"), "本次画面的逐项观察 specialties")
    expected, actual = set(plan["specialties"]), set(rows)
    need(actual == expected, "专项与开工清单不符，缺少 " + str(sorted(expected-actual)) +
         "，未登记 " + str(sorted(actual-expected)))
    index={}
    for key, item in rows.items():
        row = obj(item, key + " 实际核对")
        for field in ("control", "at", "result"):
            word(row.get(field), key + " " + field)
        view = word(row.get("view"), key + " 预览文件")
        need(view in event["views"], key + " 引用了本阶段 views 之外的画面")
        if plan["motion"]!=["static"]:
            shot=plan.get("shot") if event.get("step")=="finish" else None
            trace_samples(row,event["views"],evidence or {},movies or set(),key,shot,index)


def check_comparison(root,event,evidence,prior=None,plan=None):
    """A previous take must be paired with a current one, not silently discarded."""
    test=obj(event.get("compare"),"返看须在 compare 对照同机位同帧")
    for key in ("variable","prediction","finding","tradeoff"):
        word(test.get(key),"compare."+key)
    def sample(key):
        mark=test.get(key)
        need(isinstance(mark,list) and len(mark)==3 and type(mark[0]) is int,
             "compare."+key+" 须为 [帧号,画面,机位]")
        return mark[0],word(mark[1],"画面"),word(mark[2],"机位")
    t0,before,cam0=sample("before")
    t1,after,cam1=sample("after")
    need((t0,cam0)==(t1,cam1),"返看必须对齐原机位和同一帧")
    need(after in event["views"] and after in evidence,"改后画面必须来自本次 views")
    need(before!=after and before not in event["views"],"必须保留独立对照，不能复用本次画面")
    if prior:need(before in prior,"对照应指向上一轮实测画面")
    old=data_path(root,before)
    need(all(not old.samefile(data_path(root,name)) for name in event["views"]),
         "前后画面不能是同一文件或它的别名")
    if plan is not None:
        # The comparison must refer to a time and source actually reviewed in this pass.
        anchors={(t,name) for row in event["specialties"].values() for t,name,_ in row["trace"]}
        need((t1,after) in anchors,"当前对照帧和文件必须出现在本轮专项 trace")
        if event["step"]=="finish" and plan.get("shot"):
            first,last=plan["shot"]["range"]
            need(first<=t1<=last,"不能引用交付范围外的对照帧")
    visual(root,{"views":[before]},evidence,False)
    # Identical results are valid negative tests, not proof of a visual improvement.
    if evidence[before]==evidence[after]:
        word(test.get("unchanged"),"相同画面需说明独立采集、未见改变和据此排除的解释")


def check_look(plan,event):
    look=obj(event.get("look"),"缺少独立画面首读 look，先看画面再揭示实现")
    need(look.get("mode") in ("independent","self"),"须区分独立评审与单人复看")
    word(look.get("source"),"独立评审来源或单人复看的限制")
    key=word(look.get("focus"),"首读后定位到专项")
    frame=look.get("frame")
    need(key in plan["specialties"] and type(frame) is int and
         any(frame==point[0] for point in event["specialties"][key]["trace"]),
         "首读须定位到本次实际专项与 trace 帧")
    saw=word(look.get("saw"),"首读所见")
    delta=word(look.get("delta"),"对照目标和反证后的差异")
    need(saw!=delta,"首读与揭示后的判断要分开")
    verdict=look.get("verdict")
    need(verdict in ("keep","rechecked"),
         "视觉差距未收敛，缺失、太弱、误判先返看或返修，待验先补证，见 workflow/visual-check")
    return verdict

def check_shot_bindings(proof, expected):
    if not expected:
        return
    bindings = obj(proof.get("shot_bindings"), "镜头系统的重开绑定回读 shot_bindings")
    need(set(bindings) == set(expected), "重开绑定必须覆盖本次所有系统")
    used = set()
    for system in expected:
        rows = bindings[system]
        need(isinstance(rows, list) and rows, system + " 没有实际组件记录")
        for raw in rows:
            row = obj(raw, system + " 组件记录")
            actor = word(row.get("actor"), system + " 实际序列及父绑定 ID")
            child = word(row.get("component"), system + " 实际组件绑定 ID")
            need(actor != child and (actor,child) not in used, "父子绑定混用或重复登记")
            used.add((actor, child))
            need(type(row.get("auto_activate")) is bool, system + " 缺少最终组件的实际 auto_activate")
            word(row.get("activation"), system + " 实际激活来源和生命周期区间")
            need(row.get("single_start") is True, system + " 未核实排除重复启动")

def check_loop(event, proof, evidence):
    loop = obj(proof.get("loop_test"), "循环实测 loop_test")
    for tag in ("wrap", "seek", "stop", "restart"):
        row = obj(loop.get(tag), "循环验证 " + tag)
        word(row.get("at"), tag + " 实际时刻或操作顺序")
        word(row.get("result"), tag + " 观察结果")
        view = word(row.get("view"), tag + " 本次原始预览")
        need(view in event["views"] and view in evidence, tag + " 必须引用本阶段预览")

def check_shot_cues(plan, event, proof, evidence):
    first, last = plan["shot"]["range"]
    for key, row in event["specialties"].items():
        marks = row.get("frames")
        need(isinstance(marks, list) and marks and
             all(type(i) is int and first <= i <= last for i in marks),
             key + " 必须列出原交付区间内的实际复核帧 frames")
        need(marks == sorted(set(marks)), key + " 复核帧必须按原时间递增且不重复")
        need(evidence.get(row["view"].strip()) == proof["decoded"]["sha256"],
             key + " 整镜复核必须指向本次逐帧解码的成片")

def object_scope(p, event):
    """Keep unresolved FX subjects out of a write batch. Never infer consent from prose."""
    raw = event.get("geometry", {} if p["scope"] == "local" else None)
    need(isinstance(raw, dict), "先清点模型与外部载体 geometry，没有相关对象填 {}")
    pending, units = [], {}
    allowed = {"external": {"reuse", "anchor"}, "carrier": {"reuse", "build"},
               "special": {"pending", "dcc-rig", "existing-rig", "static", "reuse", "graphic", "defer"}}
    for key, value in raw.items():
        name = word(key, "对象名")
        need(name == key and name not in units, "对象名称含首尾空格或重复")
        row = obj(value, name)
        kind, action = row.get("kind"), row.get("action")
        need(kind in allowed and action in allowed[kind],
             name + " 对象类别或处理方式不符。外部场景和本体只能复用或取锚点")
        word(row.get("reason"), name + " 画面依据与分工")
        if kind == "special":
            if action == "pending":
                pending.append(name)
            else:
                decision = word(row.get("decision"), name + " 缺用户对该对象的真实决定与来源，先询问")
                need(decision.casefold() not in {"待确认", "未确认", "继续", "自由发挥", "自行决定", "pending", "待定"},
                     name + " 仍未明确逐件决定，先询问")
        if p["scope"] == "local":
            need(action not in {"build", "static", "dcc-rig"}, "局部调整禁止新建模型或动作")
        units[name] = row
    p["geometry"] = units
    return pending


def cue_plan(raw, label, timed):
    """Each placement has its own anchor, pose and root display-frame coordinates."""
    need(isinstance(raw, dict) and bool(raw) == timed,
         label + " 序列按独立投放 ID 列出 cues 对象，纯资产省略")
    result = {}
    for key, item in raw.items():
        cue = word(key, label + " 投放 ID")
        need(cue == key and cue not in result, label + " 投放 ID 重复或含首尾空格")
        row = obj(item, cue)
        for k in ("anchor", "pose"):
            word(row.get(k), cue + " " + k)
        times = row.get("frames")
        need(isinstance(times, list) and len(times) == 2 and all(map(number, times))
             and times[0] <= times[1], cue + " 需给 SQ 激活帧与不早于激活的对齐帧")
        result[cue] = row
    return result


def plan_events(raw, systems, timed):
    """One event type per NS, independent cue IDs for repeated placements."""
    need(isinstance(raw, dict), "events 须按独立事件类型列出 NS 和发射器分工")
    by_system, used, names = {}, set(), set()
    for key, entry in raw.items():
        label = word(key, "独立事件")
        need(label not in names, "事件类型重复")
        names.add(label)
        row = obj(entry, label)
        ns = word(row.get("system"), label + " 系统路径")
        need(ns not in by_system, "不同独立事件不得塞进一个 NS，同类重复投放合并到 cues")
        roles = unique_names(row.get("roles"), label + " 发射器职责")
        need(roles, "至少列出一项发射器职责")
        cues = cue_plan(row.get("cues", {}), label, timed)
        need(not used.intersection(cues), "不同投放的 ID 重复")
        used.update(cues)
        by_system[ns] = dict(event=label, roles=roles, cues=cues)
    need(set(by_system) == set(systems), "独立事件须逐一覆盖本批 NS")
    return by_system


# These checks validate evidence structure, consistency and provenance. The actual
# pixels, material graph, tool permissions and capture time must be verified in UE.
LAYER_MODES=("flow","reveal","hybrid","change","steady","geometry")

def sweep_intents(p, e, cues, field="sweep_intent"):
    raw=e.get(field,"flow")
    if isinstance(raw,str):
        raw=dict.fromkeys(cues,raw)
    need(isinstance(raw,dict) and set(raw)==set(cues) and
         all(v in ("flow","reveal","hybrid") for v in raw.values()),
         field+" 必须为 flow / reveal / hybrid，或按实际单程投放逐项指定")
    p.setdefault("sweep_intent",{}).update(raw)

def meets_motion(actual, planned):
    return actual==planned or (actual=="hybrid" and planned in ("flow","reveal"))

def asset_path(value,label):
    path=word(value,label)
    need(re.fullmatch(r"/[^/.\s:]+(?:/[^/.\s:]+)+(?:\.[^/.\s:]+)?",path),
         label+" 须为完整包路径或对象路径")
    return path

def check_mesh(row):
    need(row.get("override") is True,"Mesh Renderer 必须开启 Override Materials 材质重载")
    slots=obj(row.get("slots"),"Mesh Renderer 目标网格和重载槽 slots")
    for key,value in slots.items():
        need(re.fullmatch(r"(0|[1-9]\d*):(0|[1-9]\d*)",key),"用网格索引:槽索引标识重载项")
        item=obj(value,key+" 材质重载")
        asset_path(item.get("mesh"),key+" 实际网格路径")
        source=item.get("source")
        need(source in ("override","user"),key+" 槽缺失、默认材质回退或重载来源未核实")
        if source=="user":word(item.get("parameter"),key+" 实际供值的用户参数及组件")
        target=asset_path(item.get("expected"),key+" 目标 MI 路径")
        need(target==item.get("bound")==item.get("effective"),
             key+" 目标、重载解析值与实际绘制的来源 MI 不一致")
    return set(slots)

def emitter_manifest(plan,proof,ns):
    """Compiled stack and real emitter IDs are separate from planned art roles."""
    system=obj(proof.get("systems"),"实际系统").get(ns)
    rows=obj(obj(system,ns).get("emitters"),ns+" 实际发射器清单 emitters")
    roles={}
    if plan["scope"]!="local":
        roles=obj(obj(proof.get("emitter_roles"),"发射器对应关系").get(ns),ns+" 职责与实际发射器")
        planned=set(plan["layout"][ns]["roles"])
        need(planned<=set(roles) and all(word(v,k+" 发射器 ID") in rows for k,v in roles.items()),
             ns+" 发射器职责与实测清单不符")
        need(len({roles[k] for k in planned})==len(planned),"独立职责必须与实测发射器一致")
    modes=set()
    names=set()
    kinds=set()
    for emitter,item in rows.items():
        need(word(emitter,"发射器 ID")==emitter,"使用实际发射器 ID")
        row=obj(item,emitter)
        renderers=row.get("renderers")
        if renderers=={}:
            word(row.get("downstream"),emitter+" 无绘制时提供实际下游")
            continue
        particle=row.get("particles")
        need(particle in ("general","free","attached","detach"),emitter+" 填写粒子运动类型 particles")
        kinds.add(particle)
        if particle=="detach":
            need("detach" in plan["motion"],"真实离体须登记 detach 和 fx-breakup")
        for renderer,spec in obj(renderers,emitter+" 实测 renderers").items():
            word(renderer,"Renderer 标识")
            kind=obj(spec,renderer).get("kind")
            need(kind in ("mesh","sprite","ribbon","other"),renderer+" 未识别的 Renderer 类型")
            slots=set()
            if kind=="mesh":
                slots=check_mesh(spec)
            elif kind in ("sprite","ribbon"):
                asset_path(spec.get("material"),renderer+" 实际材质")
            else:
                word(spec.get("driver"),renderer+" 其他绘制类型与实际入口")
            used=set()
            for layer,v in obj(spec.get("layers"),renderer+" 绘制层与输入 layers").items():
                word(layer,"绘制层名")
                mode=obj(v,layer).get("mode")
                need(mode in LAYER_MODES,layer+" 缺少可验证的层内动作 mode")
                word(v.get("control"),layer+" 实际输入与时间源 control")
                if slots:
                    slot=word(v.get("slot"),layer+" 实际材质槽 slot")
                    need(slot in slots,layer+" 没有对应的材质重载")
                    used.add(slot)
                wanted=plan.get("layer_intents",{}).get(layer)
                if wanted:need(meets_motion(mode,wanted),layer+" 实际材质运动与原定意图不符")
                modes.add(mode)
                if v.get("stroke") is True:
                    need(mode in ("flow","reveal","hybrid"),"单程主笔要能跟踪流过或显露")
                    modes.add("stroke/"+mode)
                names.add(layer)
            need(used==slots,renderer+" 每个目标重载槽都要对应实际绘制层")
    for gap in plan.get("reference_checks",[]):
        if gap["owner"]!=ns:continue
        if "detach" in gap["motion"]:
            need("detach" in kinds,ns+" 原片补查的离体粒子必须来自该系统")
        if "surface" in gap["motion"]:
            need(modes.intersection(("flow","hybrid","reveal","change")),ns+" 补查的材质运动必须来自该系统")
    assigned=plan.get("layer_systems",{})
    need(all((label in names)==(owner==ns) for label,owner in assigned.items()),
         ns+" 计划层漏验或归入了错误的系统")
    for cue in plan.get("layout",{}).get(ns,{}).get("cues",{}):
        wanted=plan.get("sweep_intent",{}).get(cue)
        if wanted:need_motion(modes,wanted,ns+" "+cue)
    if len(plan["systems"]+plan.get("additional_systems",[]))==1 and plan["systems"][0:1]==[ns] and "" in plan.get("sweep_intent",{}):
        need_motion(modes,plan["sweep_intent"][""],ns)
    return rows,roles,modes,names,kinds

def need_motion(modes,wanted,key):
    actual={m.split("/",1)[1] for m in modes if m.startswith("stroke/")}
    if "hybrid" in actual:actual.update(("flow","reveal"))
    required={"flow","reveal"} if wanted=="hybrid" else {wanted}
    need(required<=actual,key+" 缺少约定的主纹流动或固定显露")

def check_inventory(plan,proof,systems,approved=None):
    by_system={}
    modes,names,kinds=set(),set(),set()
    for ns in systems:
        rows,roles,m,n,k=emitter_manifest(plan,proof,ns)
        by_system[ns]=m
        if approved is not None:
            need(approved.get(ns)==digest([rows,roles]),ns+" 与独显时的清单、材质或调节入口不一致，须重验")
        modes.update(m)
        names.update(n)
        kinds.update(k)
    if systems:check_coverage(plan,modes,names,kinds)
    return by_system

def check_coverage(plan,modes,names,kinds):
    need(set(plan.get("layer_intents",{}))<=names,"已计划的视觉层缺少实际 Renderer 和材质运动")
    if "detach" in plan["motion"]:need("detach" in kinds,"缺少实际离体粒子层")
    if "surface" in plan["motion"]:
        need(modes.intersection(("flow","hybrid","reveal","change")),"surface 未发现有动作的材质层")
    if "" in plan.get("sweep_intent",{}):need_motion(modes,plan["sweep_intent"][""],"资产单程")

def check_layer_take(name,spec,item):
    mode=spec["mode"]
    obs=obj(item,name+" 实际观察")
    need(obs.get("mode")==mode,name+" 观察与实测通道不一致")
    word(obs.get("result"),name+" 实际形状或交接")
    if mode in ("steady","geometry"):
        word(obs.get("reason"),name+" 留稳或只随载体运动的画面依据")
        return
    times=obs.get("times")
    need(isinstance(times,list) and len(times)==2 and all(map(number,times)) and times[0]<times[1],
         name+" 必须给出同一顺播内两个先后时刻 times")
    word(obs.get("reference"),name+" 载体参照")
    a=word(obs.get("before"),name+" 前一时刻相对位置或形状")
    b=word(obs.get("after"),name+" 后一时刻相对位置或形状")
    need(a!=b,name+" 两个时刻没有可分辨的相对变化")
    if mode in ("flow","hybrid"):
        word(obs.get("landmark"),name+" 随主纹流过的同一特征 landmark")
        need(obs.get("relative") is True,name+" 未确认纹理相对载体移动")
    if mode in ("reveal","hybrid"):
        fixed=word(obs.get("fixed"),name+" 保持固定的图案和显露方向")
        need(fixed!=str(obs.get("landmark","")).strip(),name+" 区分移动特征与固定特征")
    if mode=="change":
        word(obs.get("signal"),name+" 实际改变的纹理、边界或材质输出")

def check_emitter_takes(root,plan,ns,proof,q,evidence,system_media):
    rows,roles,modes,names,kinds=emitter_manifest(plan,proof,ns)
    reviews=obj(proof.get("emitter_review"),"缺少逐发射器核验 emitter_review")
    need(set(reviews)==set(rows),"逐发射器独显记录与实测发射器清单不一致")
    used={evidence[n] for n in system_media}
    single=sum(bool(x["renderers"]) for x in rows.values())==1
    dynamic={"flow","hybrid","reveal","change"}
    for emitter,spec in rows.items():
        take=obj(reviews[emitter],emitter+" 独显")
        renderers=spec["renderers"]
        if not renderers:
            word(take.get("response"),emitter+" 下游响应")
            continue
        need(take.get("isolated") is True and take.get("restored") is True,
             emitter+" 必须确认该发射器单独可见并恢复其他绘制")
        word(take.get("perspective"),emitter+" 目标透视所见")
        moving=(plan["motion"]!=["static"] or spec["particles"] in ("free","detach")
                or any(layer["mode"] in dynamic for rr in renderers.values() for layer in rr["layers"].values()))
        need(take.get("playback") in (("continuous",) if moving else ("continuous","static")),
             emitter+" 动态发射器须连续播放")
        movies=visual(root,take,evidence,moving)
        angles=space_evidence(root,take,evidence,q,ns,emitter)
        media={evidence[n] for n in list(take["views"])+angles}
        if not used.isdisjoint(media):
            need(single and system_media.isdisjoint(list(take["views"])+angles),
                 "发射器独显、其他发射器和全系统必须各有独立采集")
            word(take.get("recapture"),"单个可见发射器与完整系统画面相同时须说明独立复采条件")
        used.update(media)
        key=ns if single else dump([ns,emitter])
        remember_take(root,q["seen"],key,take["views"],evidence,take)
        if {evidence[n] for n in angles}!={evidence[n] for n in take["views"]}:
            remember_take(root,q["seen"],key,angles,evidence,take)
        if moving:trace_samples(take,take["views"],evidence,movies,emitter)
        layers=obj(take.get("layers"),emitter+" 逐绘制层的实际变化")
        need(set(layers)==set(renderers),emitter+" 漏验或多出 Renderer")
        for renderer,entry in renderers.items():
            observed=obj(layers[renderer],renderer+" 实测变化")
            need(set(observed)==set(entry["layers"]),renderer+" 漏验或多出视觉层")
            for name,layer in entry["layers"].items():
                check_layer_take(name,layer,observed[name])
        if spec["particles"]!="general":
            motion=obj(take.get("particle_test"),emitter+" 细粒与离体实测 particle_test")
            for k in ("form","spawn","source_test","tail"):
                word(motion.get(k),emitter+" "+k)
            follow=spec["particles"]=="attached"
            need(motion.get("follows") is follow,emitter+" 移动、转向或停发后旧粒子的跟随关系不符")
    coverage=q.setdefault("coverage",{})
    coverage[ns]=[sorted(modes),sorted(names),sorted(kinds)]
    if len(q["pending"])==1:
        totals=[set().union(*(coverage[key][i] for key in q["order"])) for i in range(3)]
        check_coverage(plan,*totals)
    q.setdefault("manifests",{})[ns]=digest([rows,roles])


def plan_layers(p, event):
    """Visual roles are independent of simulation, placement and the write list."""
    required = (p["scope"] != "local" and p["approach"] in ("named", "creative")
                and "sweep" in p["motion"])
    if "single_layer_reason" in event:
        need("visual_layers" not in event, "visual_layers 与 single_layer_reason 只选一项")
        p["single_layer_reason"] = word(event["single_layer_reason"], "有意保留单层的画面依据")
    elif required or "visual_layers" in event:
        layers = obj(event.get("visual_layers"), "visual_layers（有意保留单层可改填 single_layer_reason）")
        need(len(layers) > 1, "仅保留单层时请写 single_layer_reason")
        rows = {}
        for name, entry in layers.items():
            need(name == word(name, "视觉层名"), "视觉层名含首尾空格")
            rows[name] = word(entry, name + " 形体、前后、时序与调节入口")
        need(len(set(rows.values())) == len(rows), "visual_layers 各层需说明不同的画面作用")
        p["visual_layers"] = rows
        if p["systems"] or p.get("additional_systems"):
            intents=event.get("layer_intents")
            if intents is None and "layer_intents" in p:
                intents={k:p["layer_intents"].get(k) for k in rows}
            need(isinstance(intents,dict) and set(intents)==set(rows) and
                 all(v in LAYER_MODES for v in intents.values()),"layer_intents 必须逐层说明材质运动意图")
            p["layer_intents"]=intents
            systems=p["systems"]+p.get("additional_systems",[])
            owners=event.get("layer_systems",{})
            need(isinstance(owners,dict) and set(owners)<=set(rows),"layer_systems 只能指向已规划层")
            by_event={row["event"]:ns for ns,row in p.get("layout",{}).items()}
            assigned={}
            for name in rows:
                auto=systems[0] if len(systems)==1 else by_event.get(name.partition("/")[0])
                owner=owners.get(name,p.get("layer_systems",{}).get(name,auto))
                need(owner in systems,name+" 多系统层名用事件名/层名，或填写 layer_systems 对应系统路径")
                assigned[name]=owner
            p["layer_systems"]=assigned
    if not p.get("visual_layers"):
        need("layer_intents" not in event and "layer_systems" not in event,"有 visual_layers 才能登记 layer_intents")
        p.pop("layer_systems",None)
        p.pop("layer_intents",None)


def plan_motion(p, event):
    timed = p["deliver"] in ("sequence", "shot")
    if timed:
        p["sequence"] = word(event.get("sequence"), "实际 SQ 路径")
        p["stage"] = word(event.get("stage"), "沿用的关卡及取景基准 stage")
    else:
        need("sequence" not in event and "stage" not in event, "交付 SQ 请用 sequence 或 shot，纯资产不得改场景")
    if p["scope"] != "local":
        p["layout"] = plan_events(event.get("events", {}), p["systems"], timed)
        if timed and len(p["systems"]) == 1:
            p["one_system"] = word(event.get("one_system"), "只用一种 NS 时说明为何同属一个单效或同类重复投放 one_system")
    motion = set(p["motion"])
    if "sweep" in motion:
        need("surface" in motion, "单程 UV 须同时检查表面运动 surface")
        if "fx-trail" not in p["specialties"]:
            p["non_arc"] = word(event.get("non_arc"), "弧光应选 fx-trail，其他单程贴片须说明非弧面载体 non_arc")
        if timed and p["scope"] != "local":
            ids = unique_names(event.get("sweep_cues"), "使用单程 UV 的所有投放 sweep_cues")
            groups = [set(row["cues"]) for row in p["layout"].values()]
            need(ids and set(ids) == set().union(*(g for g in groups if g.intersection(ids))),
                 "sweep_cues 须按实际 NS 覆盖同类全部投放，不能漏项或虚构 ID")
            p["sweep_cues"] = ids
        sweep_intents(p,event,p.get("sweep_cues",[""]))
    else:
        need("sweep_intent" not in event,"只有单程运动才登记 sweep_intent")
    plan_layers(p, event)
    if motion & {"model", "swarm"}:
        models = obj(event.get("models"), "集群或程序化模型的单体与驱动 models")
        valid = {"jointed": {"dcc-rig", "existing-rig"},
                 "rigid": {"niagara", "transform", "dcc-rig", "existing-rig"},
                 "surface": {"material", "dcc-rig", "existing-rig"}}
        for name, raw in models.items():
            word(name, "模型单元")
            unit = obj(raw, name)
            kind, driver = unit.get("kind"), unit.get("driver")
            need(kind in valid and driver in valid[kind],
                 "多关节须用本地骨骼动画或已验证骨骼，禁止零件逐帧打键。请核对模型类型与驱动")
            word(unit.get("source"), name + " 实际来源或计划制作位置")
            geo = obj(p["geometry"].get(name), name + " 必须先列入 geometry")
            choice = geo["action"]
            need(geo["kind"] != "external" and choice not in {"defer", "anchor", "graphic"},
                 name + " 外部本体仅取挂点或运动，当前决定不含实体动作")
            if choice != "pending":
                rigs = {"dcc-rig", "existing-rig"}
                if driver in rigs or choice in rigs:
                    need(geo["kind"] == "special" and choice == driver,
                         name + " 骨骼路线与用户决定不一致，禁止自行建模或改用其他驱动")
            if "swarm" in motion:
                word(unit.get("group"), name + " 群体运动来源")
        p["models"] = models
    else:
        need("models" not in event, "有模型动画计划时请选择 model 或 swarm")
    for key, geo in p["geometry"].items():
        if geo["action"] in {"dcc-rig", "existing-rig"}:
            need(key in p.get("models", {}), key + " 需登记同名单体、骨骼动作和驱动 models")


def check_production(p, proof, expected, complete):
    actual_modes=check_inventory(p,proof,expected)
    if p.get("visual_layers"):
        planned = p["visual_layers"]
        review = proof.get("layer_review", {})
        need(isinstance(review,dict), "layer_review 须为按层名索引的对象")
        covered = set(review)
        for name, entry in review.items():
            word(entry, name + " 静音与恢复后的实际观察")
        need(review != planned, "不能把开工计划作为整组观察记录")
        groups = proof.get("layer_groups", [])
        need(isinstance(groups,list), "layer_groups 须为数组")
        for g in groups:
            row = obj(g, "共用输入的组合对照")
            keys = unique_names(row.get("layers"), "组合所含的视觉层")
            need(len(keys)>=2 and covered.isdisjoint(keys), "须区分组合对照与已独立验证的层")
            word(row.get("shared"), "共用的调节入口与不能单验的原因")
            word(row.get("result"), "组合对照的实际观察")
            covered.update(keys)
        need(covered == set(planned), "layer_review 与 layer_groups 须覆盖本轮全部层")
    else:
        need(not proof.get("layer_review") and not proof.get("layer_groups"),"未登记的视觉层不可补填验收")
    if p["scope"] != "local" and expected:
        mapping = obj(proof.get("emitter_roles"), "发射器职责与实际名称 emitter_roles")
        need(set(mapping) == set(expected), "本阶段必须逐个系统读回发射器分工")
        for ns in expected:
            actual = obj(mapping[ns], ns + " 发射器回读")
            roles = set(p["layout"][ns]["roles"])
            need(roles <= set(actual), ns + " 缺少计划内的发射器职责")
            for role, emitter in actual.items():
                word(role, "发射器职责")
                word(emitter, ns + " 实际发射器标识")
            need(len({actual[k].strip() for k in roles}) == len(roles),
                 ns + " 独立模拟职责错误地共用一个发射器，共享模拟只登记一个职责")
    if complete and p["deliver"] in ("sequence", "shot"):
        need(proof.get("sequence") == p["sequence"], "保存重开后的 SQ 路径不符")
        need(proof.get("played") is True, "缺少 SQ 实际回放")
        need(proof.get("stage") == p["stage"] and proof.get("stage_unchanged") is True,
             "展示基准不符或未排除额外场景改动")
        word(proof.get("sequence_review"), "SQ 独播、合播、回拖、重播和收尾观察")
        check_shot_bindings(proof, expected)
        if p["scope"] != "local":
            for ns in expected:
                rows = proof["shot_bindings"][ns]
                cues = unique_names([x.get("cue") for x in rows], ns + " 实际投放 ID")
                need(set(cues) == set(p["layout"][ns]["cues"]), ns + " SQ 投放缺失或多出")
                for x in rows:
                    word(x.get("life_cycle"), ns + " 生命周期轨与真实区间")
                    cue = x["cue"]
                    planned = p["layout"][ns]["cues"].get(cue)
                    need(planned and x.get("anchor") == planned["anchor"], ns + " 投放锚点不符")
                    frames = x.get("frames")
                    need(frames == planned["frames"] and all(map(number, frames)),
                         cue + " 激活或对齐帧不符，请核对时基、预卷和偏移")
                    word(x.get("pose"), cue + " 实际位置、朝向与空间")
                    need(x.get("placement_ok") is True, cue + " 未确认实际落位和朝向")
                    word(x.get("tail"), cue + " 实际停发和余尾观察")
    if p.get("models") and (complete or any(
            unit["driver"] in ("dcc-rig", "existing-rig") for unit in p["models"].values())):
        checks = obj(proof.get("model_checks"), "模型运动回读 model_checks")
        need(set(checks) == set(p["models"]), "单体动画回读与模型计划不符")
        for name, model in p["models"].items():
            row = obj(checks[name], name + " 模型核对")
            need(row.get("driver") == model["driver"], name + " 实际运动驱动与计划不符")
            need(row.get("per_piece_keys") is False, name + " 未排除用零件变换键模拟关节")
            word(row.get("unit"), name + " 单体姿态与时间复查")
            if "swarm" in p["motion"]:
                word(row.get("group"), name + " 群体聚散、相位与重播")
            if model["driver"] in ("dcc-rig", "existing-rig"):
                fields = ["mesh", "skeleton", "animation", "playback"]
                if model["driver"] == "dcc-rig":
                    fields += ["source_file", "export_file"]
                for field in fields:
                    word(row.get(field), name + " 骨骼动画核对 " + field)
    if complete and "sweep" in p["motion"]:
        checks = obj(proof.get("sweep_check"), "单次 UV 核对 sweep_check")
        if p.get("sweep_cues"):
            need(set(checks) == set(p["sweep_cues"]), "单程 UV 复查必须覆盖登记的每次投放")
        else:
            checks = {"单次 UV": checks}
        for cue, value in checks.items():
            sweep = obj(value, cue)
            mode = sweep.get("mode")
            need(mode in ("flow", "reveal", "hybrid"), cue + " 单程 mode 须为 flow、reveal 或 hybrid")
            wanted=p["sweep_intent"][cue if p.get("sweep_cues") else ""]
            need(meets_motion(mode,wanted),cue+" 单程意图不符，显露不能代替主纹流动")
            if actual_modes:
                selected=[m for ns,m in actual_modes.items() if not p.get("sweep_cues")
                          or cue in p["layout"][ns]["cues"]]
                need_motion(set().union(*selected),mode,cue)
            if mode in ("flow", "hybrid"):
                word(sweep.get("landmark"), cue + " 同一主纹特征与三段相对位置 landmark")
            if mode in ("reveal", "hybrid"):
                word(sweep.get("fixed"), cue + " 固定图形、参照与显露方向 fixed")
            if mode == "hybrid":
                need(sweep["landmark"].strip() != sweep["fixed"].strip(), cue + " 分开说明移动与固定部分")
            need(type(sweep.get("passes")) is int and sweep["passes"] == 1,
                 cue + " 每次触发的主笔必须只经过一次")
            need(sweep.get("wrap") is False, cue + " 单次 UV 出现回绕或没有核实越界")
            for field in ("input", "enter", "middle", "exit", "replay"):
                word(sweep.get(field), cue + " 单次 UV " + field)

def required_docs(plan):
    """Keep the start checklist short. Consult additional sections at point of use."""
    docs={"SKILL","workflow-gate","fx-boundary","ue-compatibility","core/workflow","workflow/accept"}
    motion=set(plan["motion"])
    if "static" not in motion:docs.update(("motion-evidence","workflow/visual-check"))
    if plan["systems"] or plan.get("additional_systems"):docs.add("workflow/emitter-review")
    if plan["scope"]!="local":
        docs.update(("core/layers","workflow/build"))

        if "static" not in motion:docs.add("technique-choice")
        if "static" not in motion:docs.add("core/rhythm")
        if plan["material"]!="none":docs.add("texture-authoring")
    if needs_material_motion(plan):docs.add("material-study")
    if plan["deliver"]!="asset":docs.update(("ns-layout","shot-review"))
    if "sweep" in motion or "fx-trail" in plan["specialties"]:docs.add("arc-sweep")
    if motion & {"model","swarm"} or any(x["kind"]=="special" for x in plan["geometry"].values()):
        docs.add("model-motion")
    if plan.get("adaptation"):docs.add("workflow/adapt")
    if plan["material"]=="guiyue":docs.add("guiyue")
    if plan["scope"]!="local" or motion!={"static"}:
        docs.update(plan["specialties"])
    return docs

def reference_docs(plan):
    docs={"SKILL","workflow-gate","design","assets","ue-compatibility","motion-evidence","workflow/visual-check"}
    docs.update({"core/rhythm","core/layers","core/workflow","workflow/build","workflow/accept"})
    docs.add("fx-boundary")
    if "surface" in plan["motion"] or "sweep" in plan["motion"]:
        docs.add("surface-design")
    if needs_material_motion(plan):docs.update(("material-study","material-motion"))
    if plan["scope"] != "local" and plan["material"] != "none":
        docs.add("texture-authoring")
    mode=plan["approach"]
    kinds=set(plan.get("sources",[mode]))
    if mode in ("reference","sketch","mixed") or plan["scope"]!="new":docs.add("reference-match")
    if "reference" in kinds and set(plan["motion"]) != {"static"}:
        docs.add("reference-time")
    if "sketch" in kinds:docs.add("art/sketch")
    if "standard" in kinds:docs.add("effect-recipes")
    if plan.get("adaptation"):docs.update(("workflow/adapt","scene"))
    if ("surface" in plan["motion"] or plan.get("noise") or
            set(plan["specialties"]) & {"element-fire","element-water","element-air"}):
        docs.add("tech/noise")
    if plan["deliver"] in ("sequence", "shot") or plan["scope"]!="new":docs.add("shot-review")
    if plan["systems"] or plan["deliver"] in ("sequence", "shot"):
        docs.add("ns-layout")
    if (set(plan["motion"]) & {"model", "swarm"} or
            any(x["kind"] == "special" for x in plan.get("geometry", {}).values())):
        docs.add("model-motion")
    if "swarm" in plan["motion"]:
        docs.add("niagara")
    if "fx-trail" in plan["specialties"] or "sweep" in plan["motion"]:
        docs.add("arc-sweep")
    if "sweep" in plan["motion"]:
        docs.update(("motion-curves","uv-motion","material-motion","single-particle","niagara"))
    if plan["systems"] or plan.get("additional_systems"):
        docs.update(("niagara","ns-layout","workflow/solo","scene","workflow/emitter-review"))
        if plan["material"]!="none" and plan["motion"]!=["static"] and plan["scope"]!="local":
            docs.add("material-motion")
    if "curve" in plan["motion"]:docs.add("motion-curves")
    if "surface" in plan["motion"]:docs.update(("uv-motion","material-motion","single-particle"))
    if "detach" in plan["motion"]:docs.update(("material-motion","niagara"))
    if set(plan["motion"]) & {"anchor","loop"}:docs.add("niagara")
    if plan["material"]=="guiyue":docs.add("guiyue")
    docs.update(plan["specialties"])
    if "static" not in plan["motion"]:
        docs.add("trace-regions")
        if plan["scope"]!="local":docs.update(("technique-choice","review-takes"))

        if plan["systems"] or plan.get("additional_systems"):docs.add("particle-variation")
    advice=transition_advice(plan).get("transition")
    if advice:docs.update((advice["guide"],advice["mix_guide"]))
    docs.update(("workflow/events","workflow/records","workflow/iteration"))
    return docs

def suggested(plan):
    return sorted(reference_docs(plan)-required_docs(plan))

def study_index(selected):
    """Expose examples at planning time. No stage change or extra approval."""
    refs=Path(__file__).resolve().parents[1]/"references"
    study={}
    for key in sorted(selected):
        need(key in CATALOG,"未知专项 "+key)
        src=refs/(key+".md")
        need(src.is_file() and src.resolve()==src,"缺少专项 "+key)
        text=src.read_text("utf-8-sig")
        title=re.search(r"(?m)^## (.+)$",text)
        links=re.findall(r"\]\(((?:effect-recipes|shipped-effect-anatomy|trail-effect-anatomy|assets|motion-curves|uv-motion|material-motion)\.md#[a-z0-9\u4e00-\u9fff-]+)\)",text)
        study[key]={"section":title.group(1) if title else CATALOG[key],
                    "read_at":["references/"+x for x in dict.fromkeys(links)]}
    return study

def rule_hashes(plan):
    base=Path(__file__).resolve().parents[1]
    docs=required_docs(plan)
    read=set(plan["read"])
    need(docs <= read,"缺少完整规范的阅读确认 "+", ".join(sorted(docs-read)))
    paths={}
    for title in sorted(read | reference_docs(plan)):
        need(re.fullmatch(r"[A-Za-z-]+(?:/[A-Za-z-]+)*",title),"规范名使用相对文档名，不带扩展名")
        path=base/"SKILL.md" if title=="SKILL" else base/"references"/(title+".md")
        need(path.is_file() and path.resolve()==path and path.stat().st_size>0,"缺少规范 "+title)
        paths[title]=fingerprint(path)
    paths["workflow_gate.py"]=fingerprint(Path(__file__).resolve())
    if plan["deliver"]=="shot":paths["inspect_shot.py"]=fingerprint(base/"scripts"/"inspect_shot.py")
    return paths

def plan_for(e, preview=False):
    invocation=obj(e.get("invocation"),"核对本次制作授权")
    need(invocation.get("authorized") is True,"须有明确的制作授权，自动触发不构成同意")
    source=word(invocation.get("source"),"实际授权的来源与范围")
    need(e.get("read_only",False) is False and e.get("scope") not in {"analysis","audit","plan","read-only"},
         "只读任务不得开工、登记记录或申请写入")
    p={k: word(e.get(k),k) for k in ("target","scope","deliver","goal","keep","criterion")}
    need(p["scope"] in ("new","revise","local"),"scope 只能是 new、revise 或 local")
    need(p["deliver"] in ("asset","sequence","shot"),"deliver 只能是 asset、sequence 或 shot")
    p["invocation"]={"authorized":True,"source":source}
    p["motion"]=unique_names(e.get("motion"),"motion")
    need(p["motion"] and set(p["motion"]) <= {"curve","loop","anchor","detach","surface","static","other","swarm","model","sweep"},
         "须按实际动作指定检查类型")
    need("static" not in p["motion"] or len(p["motion"])==1,"static 仅限静态项")
    p["primary"]=unique_names(e.get("primary"),"primary")
    need(p["primary"],"须指定主层允许写入的具体对象")
    p["optional"]=unique_names(e.get("optional",[]),"optional")
    need(set(p["primary"]).isdisjoint(p["optional"]), "必改与可选项不能重叠")
    if p["scope"]=="local" and len(p["primary"]+p["optional"])>1:
        need("curve" not in p["motion"],"曲线按同一输入单独核对，不能混入参数合批")
        p["local_owner"]=word(e.get("local_owner"),"合批须指定同一专属对象 local_owner")
    p["systems"]=unique_names(e.get("systems"),"systems")
    if not p["systems"]:
        p["no_ns"]=word(e.get("no_ns"),"无 Niagara 的原因")
        need(not re.search(r"(?:^|[/.: ])NS_",p["target"],re.I),"目标是 NS，须列出 Niagara 系统")
    for field in ("approach","basis","asset_plan","material"):
        p[field]=word(e.get(field),field)
    styles={"reference","standard","creative","sketch","named"}
    need(p["approach"] in styles|{"mixed"},"缺少制作模式")
    if p["approach"]=="mixed":
        src=unique_names(e.get("sources"),"混合来源 sources")
        need(len(src)>=2 and set(src)<=styles-{"named"},"mixed 必须逐项列出至少两种实际依据，禁止仅名称")
        p["sources"]=src
    else:
        need("sources" not in e,"多种依据必须走 mixed 并按部分区分")
    if p["approach"]=="named":
        need(p["scope"]=="new","只有新作仅给名称时才可用 named")
    if "adaptation" in e:
        p["adaptation"]=word(e["adaptation"],"用户明确要求的适配范围")
    if "noise" in e:
        need(type(e["noise"]) is bool,"noise 必须是布尔值")
        p["noise"]=e["noise"]
    need(p["material"] in ("guiyue","existing","none"),"须声明材质选择")
    if p["deliver"]=="shot":p["shot"]=target_shot(e)
    simple=p["scope"]=="local" and p["deliver"]=="asset" and p["motion"]==["static"]
    p["specialties"]=({} if simple and e.get("specialties",{})=={} else
                      select_specialties(e.get("specialties"), p["motion"]))
    pending = object_scope(p, e)
    if pending:
        need(preview, "特殊模型先逐件确认，尚未决定 " + "、".join(pending))
        # A draft may legitimately have no driver yet. Do not make the author
        # invent a DCC plan in order to find out which subjects need a decision.
        return {"ask_before_build":pending, "write_permit":False, "reroute":True,
                "required":sorted(required_docs(p)), "specialties":p["specialties"],
                "studies":study_index(p["specialties"]), "scope":p["scope"],
                "approach":p["approach"], "deliver":p["deliver"],
                "sequence":["confirm affected subjects", "route again"]}
    plan_motion(p,e)
    plan_exploration(p,e)
    if preview:
        return {"required":sorted(required_docs(p)), "recommended":suggested(p), "specialties":p["specialties"],
                "studies":study_index(p["specialties"]), **transition_advice(p),
                "trial":trial_advice(p,"route"),
                **({"visual_check":dict(guide="motion-evidence",records="workflow/visual-check",
                        hint="从画面提可推翻的预测，先试最影响动作的一处。独显查首尾，合成先盲看再逐项对照，退步就回退。")}
                   if p["motion"]!=["static"] else {}),
                **({"solo_order":p["systems"],"solo_guide":"workflow/solo","view_guide":"scene",
                    "emitter_guide":"workflow/emitter-review",
                    "design_hint":"按运动分组。每个可见发射器独显四视图，核实材质重载、逐层动静和细粒运动，再恢复整套 NS 独播并合看。"}
                   if p["systems"] else {}),
                "layout":p.get("layout",{}), "sequence_asset":p.get("sequence"),
                **{k:p[k] for k in ("visual_layers", "layer_intents", "layer_systems", "single_layer_reason", "sweep_intent") if k in p},
                "models":p.get("models",{}), "ask_before_build":pending,
                "stage":p.get("stage"),
                "scope":p["scope"],"approach":p["approach"],"deliver":p["deliver"],
                "sequence":["start","local","finish"] if p["scope"]=="local" else
                           ["start","main","details if justified","finish"],
                "write_permit":False}
    p["read"]=unique_names(e.get("read"),"read")
    p["hashes"]=rule_hashes(p)
    return p

def local_inputs(p,raw):
    need(raw.get("local_owner")==p["local_owner"],"合批对象必须与 local_owner 一致")
    values=obj(raw.get("inputs"),"同一对象的原始 inputs")
    need(set(p["primary"]+p["optional"])<=set(values),"合批须读回所有目标参数")
    for k in p["primary"]+p["optional"]:
        v=values[k]
        need(number(v) or (isinstance(v,list) and 2<=len(v)<=4 and all(map(number,v)))
             or (isinstance(v,dict) and 2<=len(v)<=4 and all(map(number,v.values()))),
             "合批仅处理既有数值和颜色输入 "+k)
    return values

def check_inputs(p,r,touched):
    old=p["prior_inputs"]
    now=local_inputs(p,r)
    need(old.keys()==now.keys(),"合批不得增删输入")
    for k in p["primary"]+p["optional"]:
        a,b=old[k],now[k]
        need((number(a) and number(b)) or
             (isinstance(a,list) and isinstance(b,list) and len(a)==len(b)) or
             (isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys()),
             "合批不得改变参数类型或分量 "+k)
    need({k for k,v in old.items() if now[k]!=v}==set(touched),"实际参数差异与变更清单不一致")

def plan_exploration(p,e):
    """Constrain structural exploration to declared FX controls. Keep event identities fixed."""
    if "explore" not in e:return
    x=obj(e["explore"],"explore")
    need(p["scope"]!="local" and set(p.get("sources",[p["approach"]])) & {"named","creative","sketch"},
         "仅在开放创作部分允许变更自拟结构")
    need(set(x)<={"scope","layers","keep_layers","roles","cues","actions","within"},"未知 explore 字段")
    word(x.get("scope"),"本次开放的试做范围及依据")
    for k in ("layers","actions"):need(type(x.get(k,False)) is bool,k+" 须为布尔值")
    cues={n for row in p["layout"].values() for n in row["cues"]}
    for k,allowed in (("roles",set(p["systems"])),("cues",cues),("keep_layers",set(p.get("visual_layers",{}))),
                      ("within",set(p["primary"]))):
        ids=unique_names(x.get(k,[]),k)
        need(set(ids)<=allowed,"explore 引用了计划外的对象 "+k)
        x[k]=ids
    p["explore"]=x

def adjust_plan(p,e):
    changes=e.get("adjust",{})
    if not changes:return
    x=p.get("explore")
    need(x and isinstance(changes,dict),"仅可在起初已确定的 explore 内调整设计")
    need(set(changes)<={"visual_layers","layer_intents","layer_systems","single_layer_reason","roles","cues","add_motion","specialties","add_optional"},
         "调整不能修改委托、系统、模型决定、必交项或写入范围")
    if "add_optional" in changes:
        existing=set(p["primary"]+p["optional"]+p.get("extras",[]))
        for name in unique_names(changes["add_optional"],"新增内部可选项"):
            parent,_,part=name.rpartition("::")
            need(parent in x["within"] and re.fullmatch(r"[\w-]+",part)
                 and name not in existing,"限已开放的专属对象内部，不得重复或新增外部资产")
            p["optional"].append(name)
    need(not {"layer_intents","layer_systems"}.intersection(changes) or "visual_layers" in changes,"改意图时须同时回看整组 visual_layers")
    if "visual_layers" in changes or "single_layer_reason" in changes:
        need(x.get("layers") is True,"未开放重新分层")
        locked={k:p["visual_layers"][k] for k in x["keep_layers"]}
        locked_motion={k:(p["layer_intents"][k],p["layer_systems"][k]) for k in locked if k in p.get("layer_intents",{})}
        p.pop("visual_layers",None)
        p.pop("single_layer_reason",None)
        plan_layers(p,changes)
        need(all((p.get("layer_intents",{}).get(k),p.get("layer_systems",{}).get(k))==v for k,v in locked_motion.items()),"锁定层的运动意图不能改变")
        need(all(p.get("visual_layers",{}).get(k)==v for k,v in locked.items()),"禁止更改或移除已锁定的视觉层")
    if "roles" in changes:
        for ns,names in obj(changes["roles"],"变动的发射器职责").items():
            need(ns in x["roles"],"未开放该 NS 的模拟职责 "+ns)
            roles=unique_names(names,"本轮职责")
            need(roles,"不能删除系统最后一项职责")
            p["layout"][ns]["roles"]=roles
    if "cues" in changes:
        for cue,setting in obj(changes["cues"],"调整的 SQ 投放").items():
            need(cue in x["cues"],"未授权本次投放移时或移位 "+cue)
            target=next(row["cues"] for row in p["layout"].values() if cue in row["cues"])
            need(set(obj(setting,"投放变动"))<={"frames","anchor","pose"},"不能改动投放身份")
            candidate={**target[cue],**setting}
            target[cue]=cue_plan({cue:candidate},cue,True)[cue]
    if "add_motion" in changes or "specialties" in changes:
        need(x.get("actions") is True and "static" not in p["motion"],"未开放附加动态行为")
        new=unique_names(changes.get("add_motion",[]),"同一对象增加的动作")
        need(set(new)<={"curve","surface","anchor","detach","other"},"新增模型、单程、循环或改变交付范围需独立规划")
        p["motion"]=list(dict.fromkeys(p["motion"]+new))
        more=changes.get("specialties",{})
        need(isinstance(more,dict) and not set(more).intersection(p["specialties"]),"只能补充未登记的专项")
        p["specialties"]=select_specialties({**p["specialties"],**more},p["motion"])

def verify_reference(p,e,current_ns=None):
    """Only add checks for observed reference motion. Never change writable objects or design."""
    if "reference_check" not in e:return
    valid=(e.get("step")=="iterate" if current_ns is None else
           e.get("step")=="solo" and e.get("result")=="retry")
    need(valid and "adjust" not in e and "matched" not in e,
         "原片补查限正常整批试做或当前系统独播再试，不能同时改设计")
    need(p["approach"]=="reference" and p["scope"] in ("new","revise") and "static" not in p["motion"],
         "只对非局部的动态原片复刻补查")
    gap=obj(e["reference_check"],"原片新增观察")
    need(set(gap)=={"source","frames","observation","owner","motion","specialties"},
         "补查只登记原片依据与新增检查，不能改结构、投放或对象")
    word(gap["source"],"与原任务相同的参考及时间基准")
    word(gap["observation"],"原片同一特征的连续变化")
    owners=p["systems"]+p.get("additional_systems",[])
    need(word(gap["owner"],"原计划内已有对象") in (owners or p["primary"]+p["optional"]),
         "补查限原计划内的对象，有系统时须指明实际系统")
    if current_ns is not None:
        need(gap["owner"]==current_ns,"独播时只能补查当前系统")
    frames=gap["frames"]
    need(isinstance(frames,list) and len(frames)>=2 and all(type(i) is int and i>=0 for i in frames)
         and all(a<b for a,b in zip(frames,frames[1:])), "至少两处递增的原片帧号")
    more=unique_names(gap["motion"],"补查动态行为")
    need(set(more)<= {"curve","surface","anchor","detach","other"}-set(p["motion"]),
         "只补查缺失的常规运动。其他动作须独立规划")
    specs=gap["specialties"]
    need(isinstance(specs,dict),"新增专项须为对象")
    need((more or specs) and not set(specs).intersection(p["specialties"]),
         "只补查实际遗漏项，不得替换已有专项")
    motion=p["motion"]+more
    combined=select_specialties({**p["specialties"],**specs},motion)
    p["motion"],p["specialties"]=motion,combined
    p.setdefault("reference_checks",[]).append(gap)

def trial_findings(p,r):
    """Do not accept a reported fault as an artistic branch, even before final review."""
    need(r.get("stage_unchanged") is not False, "试做改变了展示环境")
    if "sweep" in p["motion"] and "sweep_check" in r:
        checks=obj(r["sweep_check"],"主纹实际观察")
        rows=checks.values() if p.get("sweep_cues") else (checks,)
        for item in rows:
            row=obj(item,"单程观察")
            need(row.get("wrap") is not True and row.get("passes",1)==1,
                 "单程主纹已报告回卷或重复，应排查")
    for ns,rows in r.get("shot_bindings",{}).items():
        for row in rows:
            need(row.get("single_start") is not False and row.get("placement_ok") is not False,
                 "发现投放位置或激活异常")
            if p["scope"]=="local":continue
            cue=row.get("cue")
            expected=p.get("layout",{}).get(ns,{}).get("cues",{}).get(cue)
            need(expected is not None and all(k not in row or row[k]==expected[k] for k in ("frames","anchor")),
                 "实际投放与当前计划不符，须在移动前登记调整")
    for name,row in r.get("model_checks",{}).items():
        need(row.get("per_piece_keys") is not True and row.get("driver")==p.get("models",{}).get(name,{}).get("driver"),
             "模型驱动与确认内容不符")

def iterate(root,state,e,r,evidence):
    """A reviewed trial opens one new batch. Unsafe reads take the repair route."""
    p=state["plan"]
    prior=state["task"]
    details=prior=="details"
    need(r.get("batch")==state["batch"],"试做回读与当前批次不符")
    need("matched" not in e,"iterate 是试做选择，已判失败请走修复")
    word(e.get("observed"),"当前画面与取舍")
    word(e.get("reason"),"下一轮具体调整和复查部位")
    touched=unique_names(r.get("changed"),"本批实测变更")
    allowed=set(p["primary"]+p["optional"]+(p.get("extras",[]) if details else []))
    try:
        need(set(touched)<=allowed,"试做发现计划外写入")
        trial_findings(p,r)
        need(r.get("protected_ok") is True and r.get("bindings_ok") is True and
             r.get("conflict") is False and not r.get("unexpected_changes"),"试做有冲突或缺少保护项与绑定实测")
        systems=p["systems"]+(p.get("additional_systems",[]) if details else [])
        verify_systems(r,systems,e)
        check_inventory(p,r,systems,state["solo"].get("manifests",{}))
        if not systems:obj(r.get("state"),"非 Niagara 试做回读")
        if p["scope"]=="local":
            need(r.get("structure_unchanged") is True,"局部试调改变了结构")
            if p.get("local_owner"):check_inputs(p,r,touched)
    except Stop as exc:
        commit(root,state,"unsafe_trial","blocked",evidence,faults=[str(exc)])
        raise
    composite_visual(root,state,e,evidence,systems)
    if p["motion"]!=["static"]:p["prior_trial"]=e["views"]
    if state["phase"]=="details":
        need(not p.get("extras"),"已批辅助项需先完成该批试做并回读，再返回主层")
    if details:
        # Already approved and tried extras become part of the composite to recheck.
        p["primary"]+=p.pop("extras")
        p["systems"]+=p.pop("additional_systems",[])
        p.pop("extra_plan",None)
    adjust_plan(p,e)
    verify_reference(p,e)
    p["read"]=list(dict.fromkeys(p["read"]+unique_names(e.get("read",[]),"本轮补读")))
    p["hashes"]=rule_hashes(p)
    for k in ("main_digest","main_proof"):p.pop(k,None)
    stage="local" if p["scope"]=="local" else "main"
    return commit(root,state,"iterate",stage,evidence,task=stage,batch=None)


def inspect_niagara(row, warnings=""):
    c=obj(row.get("compile"),"编译状态")
    issues=obj(row.get("issues",row.get("stackIssues")),"堆栈问题")
    need(c.get("aggregateStatus") in ("UpToDate","UpToDateWithWarnings") and
         all(c.get(k) is False for k in ("bIsCompiling","bIsStale","bHasErrors")), "编译未完成、状态过期、出错或证据不足")
    need(type(issues.get("numErrors")) is int and issues["numErrors"]==0, "Niagara 堆栈有错误或缺少错误数")
    need(not any("error" in str(i.get("severity","")).casefold() for i in issues.get("issues",[]) if isinstance(i,dict)),
         "堆栈明细中仍有错误")
    need(type(issues.get("numWarnings")) is int and issues["numWarnings"]>=0, "缺少堆栈警告数")
    if issues["numWarnings"] or any("warning" in str(i.get("severity","")).casefold() for i in issues.get("issues",[]) if isinstance(i,dict)) or c.get("bHasWarnings") or c["aggregateStatus"]=="UpToDateWithWarnings":
        word(warnings,"警告的内容、影响和处理")

def verify_systems(raw, expected, e):
    systems=raw.get("systems")
    if systems is None and "asset" in raw and "compile" in raw:
        systems={raw["asset"]:raw}
    systems={} if systems is None else systems
    need(isinstance(systems,dict),"systems 回读须按资产路径列出")
    need(set(expected)==set(systems),"存在未规划的 NS 或缺少目标系统回读")
    for name,row in systems.items():
        item=obj(row,"Niagara 结果")
        need(item.get("asset",name)==name,"NS 记录与资产路径不一致")
        inspect_niagara(item,e.get("warnings",""))
    need(not raw.get("problems") and not raw.get("curveProblems"),"回读报告含未解决的问题")
    return list(systems)

def number(v):
    return type(v) in (int,float) and math.isfinite(v)

def check_motion(plan,e):
    tests=obj(e.get("checks"),"实际动作核对")
    for kind in plan["motion"]:
        if kind!="curve":
            word(tests.get(kind),kind+" 观察结果")
            if kind=="detach":
                word(e.get("origin_source"),"脱离位置的来源、取样时刻和坐标变换")
            continue
        c=obj(tests.get("curve"),"代表性曲线")
        for field in ("control","axis","time_source","interpolation","finding"):
            word(c.get(field),"曲线 "+field)
        interval=c.get("span")
        need(isinstance(interval,list) and len(interval)==2 and all(map(number,interval)) and
             interval[0]<interval[1],"span 必须是相邻两键的输入区间")
        a,b=interval
        samples=c.get("inside")
        need(isinstance(samples,list) and len(samples)>=2,"至少读取两个未打键时刻，不要只看中点")
        last=a
        for pair in samples:
            need(isinstance(pair,list) and len(pair)==2 and all(map(number,pair)) and last<pair[0]<b,
                 "inside 须按时间递增，严格在两键之间，每项为 [时间,该轴数值]")
            last=pair[0]


def pair(values, label, positive=True):
    need(isinstance(values,list) and len(values)==2 and
         all(type(v) is int and (v>0 or not positive) for v in values),label+" 必须为一对有效整数")
    return values

def target_shot(entry):
    shot=obj(entry.get("shot"),"整镜交付规格 shot")
    word(shot.get("camera"),"交付相机或切镜轨")
    pair(shot.get("size"),"size")
    pair(shot.get("fps"),"fps")
    a,b=pair(shot.get("range"),"range",False)
    need(a<=b,"实际首帧不得晚于尾帧")
    return shot

def full_playback(plan,proof,movies):
    shot=plan["shot"]
    need(proof.get("camera")==shot["camera"],"回放相机或切镜轨与计划不一致")
    report=obj(proof.get("decoded"),"成片逐帧解码回读 decoded")
    need(report.get("sha256") in movies,"解码结果与实际提交的视频不一致")
    need(pair(report.get("size"),"解码尺寸")==shot["size"],"成片分辨率不符")
    n,d=shot["fps"]
    rn,rd=pair(report.get("fps"),"解码帧率")
    need(rn*d==rd*n,"成片帧率与委托不符")
    u,v=pair(report.get("time_base"),"时间基准")
    pts=report.get("pts")
    first,last=shot["range"]
    need(isinstance(pts,list) and len(pts)==last-first+1 and all(type(t) is int for t in pts),
         "实际解码帧数与原定区间不符")
    for i,t in enumerate(pts):
        # A timestamp may be rounded to the adjoining stream tick, never a whole frame.
        if i:
            need(t>pts[i-1],"解码时间戳重复或倒退")
        error=abs((t-pts[0])*u*n-i*d*v)
        need(error<=u*n and error*2<d*v,"解码时间与原交付节奏不符，核对缺帧和时间基准")

def curve_segment(raw, ref):
    c=obj(raw.get("curve"),"局部曲线原始回读")
    for k in ("control","axis","time_source"):
        word(c.get(k),"曲线 "+k)
        need(c[k]==ref[k],"局部曲线输入、轴或时间源与计划不一致")
    keys=c.get("keys")
    need(isinstance(keys,list) and len(keys)>=2 and
         all(isinstance(row,list) and len(row)==2 and all(map(number,row)) for row in keys)
         and all(b[0]>a[0] for a,b in zip(keys,keys[1:])),"须提供按输入递增的实际曲线键值")
    times=[row[0] for row in keys]
    span=c.get("span")
    need(isinstance(span,list) and len(span)==2 and all(map(number,span)) and
         any(times[i:i+2]==span for i in range(len(times)-1)),"选段两端必须是回读中的相邻键")
    mode=c.get("interpolation")
    need(mode in ("Linear","Constant","Cubic"),"必须核实选段的实际插值")
    if mode=="Cubic":
        tangents=obj(c.get("tangents"),"曲线进出切线")
        need(number(tangents.get("leave")) and number(tangents.get("arrive")),"缺少左右端实际切线斜率")
        word(tangents.get("unit"),"切线单位")
    samples=c.get("inside")
    need(isinstance(samples,list) and len(samples)>=2,"局部曲线至少需要两处无键取值")
    prev=span[0]
    for item in samples:
        need(isinstance(item,list) and len(item)==2 and all(map(number,item)) and
             prev<item[0]<span[1],"原始曲线取值必须严格位于相邻键间且递增")
        prev=item[0]
    return c

def local_curve(plan,proof,event):
    old=plan["prior_curve"]
    new=curve_segment(proof,old)
    declared=event["checks"]["curve"]
    if "shift" in declared:
        offset=declared["shift"]
        need(number(offset) and offset!=0, "shift 必须是非零的实际时间偏移")
        def moved(a,b):
            return math.isclose(a+offset,b,rel_tol=0,abs_tol=1e-7)
        need(len(old["keys"])==len(new["keys"]) and all(moved(t,u) and v==w
             for (t,v),(u,w) in zip(old["keys"],new["keys"])),"等距移时须保持全部键值与时间间距")
        need(all(old.get(k)==new.get(k) for k in ("interpolation","tangents","weights"))
             and all(moved(a,b) for a,b in zip(old["span"],new["span"])),"等距移时须保持所选段、插值、切线和权重")
        # Compare at corresponding phases. Never count a single sample twice.
        pairs=iter(new["inside"])
        matched=0
        for t,v in old["inside"]:
            for u,w in pairs:
                if moved(t,u):
                    need(math.isclose(v,w,rel_tol=1e-6,abs_tol=1e-7), "等相位取值发生变化")
                    matched+=1
                    break
                need(u<t+offset, "移时前后的段内取样需按相同相位排列")
        need(matched>=2, "至少两处相同相位的无键实测取值")
    else:
        times={t for t,_ in old["inside"]} & {t for t,_ in new["inside"]}
        need(len(times)>=2,"曲线前后必须有至少两处相同的无键时刻，整体等距移时可声明 shift")
    need(all(new[k]==declared.get(k) for k in ("control","axis","time_source","span","inside","interpolation")),
         "曲线验收与重开回读不符")
    need(any(old.get(k)!=new.get(k) for k in ("keys","interpolation","tangents","weights")) or
         (old["span"]==new["span"] and
          any(t==u and y!=z for t,y in old["inside"] for u,z in new["inside"])),
         "没有读到本次曲线改变，禁止只换取样位置")
    word(declared.get("comparison"),"修改前后的同刻位移、快慢和画面对照")

def visual(root,e,proofs,moving):
    names=unique_names(e.get("views"),"views")
    need(names,"缺少实际观察结果所用的预览")
    movie=set()
    image_hashes=set()
    files=set()
    for name in names:
        p=data_path(root,name)
        info=p.stat()
        identity=(info.st_dev,info.st_ino) if info.st_ino else p
        need(identity not in files,"同一文件的不同路径不能重复列为预览")
        files.add(identity)
        with p.open("rb") as f:
            sig=f.read(48)
        pic=sig.startswith((b"\x89PNG\r\n\x1a\n",b"\xff\xd8\xff",b"\x76\x2f\x31\x01",b"BM")) or sig[8:12]==b"WEBP"
        film=(p.suffix.casefold() in (".mp4",".mov",".m4v",".avi",".webm",".mkv") and
              ((sig[4:8]==b"ftyp" and sig[8:12].lower() not in (b"heic",b"heix",b"avif",b"avis",b"mif1",b"heif"))
               or sig[8:12]==b"AVI " or sig.startswith(b"\x1aE\xdf\xa3")))
        need((pic or film) and p.stat().st_size>48,"未识别预览文件 "+name)
        proofs[name]=fingerprint(p)
        if pic:image_hashes.add(proofs[name])
        if film:movie.add(proofs[name])
    if moving:
        need(movie or len(image_hashes)>=2,"动态效果须提供不同时刻的可区分画面或实际视频")
    return movie

def composite_visual(root,state,e,evidence,systems):
    movies=visual(root,e,evidence,state["plan"]["motion"]!=["static"])
    if len(systems)>1:
        need(digest(sorted({evidence[n] for n in e["views"]})) not in state["solo"]["seen"],
             "不得把独播画面整组复用为多系统合播")
    return movies

def snapshot(record):
    return any(isinstance(record.get(k),(dict,list)) and bool(record[k])
               for k in ("state","stacks","systems","bindings"))

def verify_view_log(root,s,evidence,q,ns,emitter):
    """Bind independent, possibly byte-identical axis stills to their capture log."""
    name=word(s.get("capture_log"),"分次画面同图须附独立采集日志 space.capture_log")
    path=data_path(root,name)
    need(name not in evidence and path.suffix.lower()==".json","采集日志须单独保存")
    log=read_file(path)
    need(log.get("ticket")==q["ticket"] and log.get("system")==ns and log.get("emitter")==emitter
         and log.get("at")==s["at"],"采集日志与本轮编号、系统、独显对象或观察时刻不符")
    word(log.get("explanation"),"同图的现场原因与核实依据")
    rows=obj(log.get("captures"),"采集日志 captures")
    need(set(rows)==set(s["files"]),"日志须覆盖正、俯、正侧三次独立实拍")
    previous={p for take in q["seen"].values() for p in take["paths"]}
    used=set(q.get("view_capture_ids",[]))
    paths=[]
    ids=[]
    phase=None
    for axis,idx in (("front",0),("top",2),("side",1)):
        row=obj(rows[axis],axis+" 采集记录")
        file=s["files"][axis].strip()
        need(row.get("file")==file and row.get("sha256")==evidence[file],axis+" 原图路径或哈希不符")
        p=data_path(root,file)
        need(p.relative_to(root).as_posix().casefold() not in previous and
             not any(p.samefile(other) for other in paths),"须提供三份独立新原图，禁止复用文件或硬链接")
        paths.append(p)
        uid=word(row.get("id"),axis+" 采集 ID").casefold()
        need(uid not in used and uid not in ids,"采集 ID 已用过")
        ids.append(uid)
        trigger=word(row.get("trigger"),axis+" 触发标识")
        t=row.get("time_s")
        projection=row.get("projection")
        need(number(t) and t>=0 and projection in ("orthographic","perspective"),axis+" 缺少有效相位或投影")
        current=(trigger,t,projection)
        need(phase is None or phase==current,"分次采集的触发、相对时间与投影须一致")
        phase=current
        # Coordinates relative to the shared anchor, with +X front and +Z up.
        for field,sign in (("offset_cm",1),("forward",-1)):
            v=row.get(field)
            need(isinstance(v,list) and len(v)==3 and all(number(c) for c in v),axis+" 缺少三维 "+field)
            norm=math.hypot(*v)
            if axis=="side" and row["offset_cm"][idx]<0:sign=-sign
            need(0<norm<math.inf and sign*v[idx]/norm>=math.cos(math.radians(1)),
                 axis+" 相机位置或光轴不符，请核对观察基准与正交方向")
    q.setdefault("view_capture_ids",[]).extend(ids)
    evidence[name]=fingerprint(path)

def space_evidence(root,e,evidence,q=None,ns=None,emitter=None):
    """Check coverage and provenance only. The artist verifies actual views and timing."""
    s=obj(e.get("space"),"独播通过前必须提交多视口核验 space")
    axes={"front","top","side"}
    word(s.get("basis"),"朝向基准与视角")
    word(s.get("at"),"同一动作时刻或静态状态")
    need(s.get("restored") is True,"确认已恢复原视口、播放和显示设置")
    observations=obj(s.get("findings"),"各方向的实际所见")
    need(set(observations)==axes,"观察须覆盖正视 front、俯视 top 与正侧 side")
    for direction in axes:
        word(observations[direction],direction+" 的实际画面")
    if s.get("mode")=="quad":
        panels=unique_names(s.get("panels"),"四视口顺序")
        need(set(panels)==axes|{"perspective"} and "files" not in s,
             "四视口须含透视、正面、俯视和正侧，按左上、右上、左下、右下标注")
        names=[word(s.get("frame"),"UE 四视口画面")]
    else:
        need(s.get("mode")=="sequential","space.mode 应为 quad 或 sequential")
        word(s.get("reason"),"无法同时观察的原因与分次对齐方式")
        files=obj(s.get("files"),"分次观察画面")
        need(set(files)==axes and "frame" not in s and "panels" not in s,
             "分次观察须给出三个方向各自的画面")
        names=unique_names(list(files.values()),"分次观察文件")
    movies=visual(root,{"views":names},evidence,False)
    if s["mode"]=="sequential":
        fingerprints={evidence[n] for n in names}
        need(fingerprints.isdisjoint(evidence[n] for n in e["views"]),
             "不能复用主视口时序画面或用换角度代替时间推进")
        if len(fingerprints)<3 or "capture_log" in s:
            need(q is not None and ns and not movies,"同图补证仅适用于本次独播的三向静帧")
            verify_view_log(root,s,evidence,q,ns,emitter)
    return names

def remember_take(root,seen,ns,names,evidence,proof):
    # A deterministic recapture can be byte-identical. Preserve the original paths.
    group=digest(sorted({evidence[n] for n in names}))
    taken=seen.setdefault(group,dict(system=ns,paths=[],captures=[]))
    paths={data_path(root,n).resolve().relative_to(root).as_posix().casefold() for n in names}
    if taken["paths"]:
        need(ns==taken["system"] and paths.isdisjoint(taken["paths"]),
             "独播画面整组重复，请提供本次独立实测")
        capture=word(proof.get("recapture"),"同一系统画面完全相同时须附新采集标识和复测条件 recapture")
        need(capture not in taken["captures"],"重复使用了同一次采集标识")
        taken["captures"].append(capture)
    taken["paths"].extend(sorted(paths))

def solo_review(root,state,e,evidence,record):
    """One artist's decision for the active system. Never infer taste from file metadata."""
    ns=state.get("current_system")
    need(state["phase"]=="review" and ns and e.get("system")==ns,
         "只能独播当前系统 "+str(ns or "（没有待验项）"))
    need(e.get("ticket")==state["ticket"],"独播 ticket 已失效，先查 status")
    q=state["solo"]
    p=state["plan"]
    result=e.get("result")
    need(result in ("pass","retry","unverified"),"独播须明确通过、再试或无法判断")
    word(e.get("observed"),"具体看到的现象或无法判断的原因")
    word(e.get("decision"),"独播取舍依据或下一步")
    if result!="unverified":
        r=record("proof")
        need(r.get("batch")==state["batch"] and r.get("ticket")==state["ticket"],
             "独播回读与当前批次或 ticket 不符")
        try:
            verify_systems(r,[ns],e)
            if result=="retry":
                for item in r.get("systems",{}).get(ns,{}).get("emitters",{}).values():
                    for spec in item.get("renderers",{}).values():
                        if spec.get("kind")=="mesh":check_mesh(spec)
            trial_findings(p,r)
            need(r.get("protected_ok") is True and r.get("bindings_ok") is True and
                 r.get("conflict") is False and not r.get("unexpected_changes"),
                 "独播发现冲突或缺少保护项与绑定实测")
            if "changed" in r:
                allowed=p["primary"]+p["optional"]+(p.get("extras",[]) if state["task"]=="details" else [])
                need(set(unique_names(r["changed"],"实际变更"))<=set(allowed),"独播发现计划外写入")
            if p["scope"]=="local":
                need(r.get("structure_unchanged") is not False,"局部调整改变了结构")
        except Stop as exc:
            commit(root,state,"unsafe_solo","blocked",evidence,faults=[str(exc)])
            raise
        moving=p["motion"]!=["static"]
        need(r.get("isolated") is True,"缺少单独可见的实测，可保留必要驱动")
        need(r.get("playback") in (("continuous",) if moving else ("static","continuous")),
             "动态独播须顺播，录制或取帧不可信时提交 unverified")
        visual(root,e,evidence,moving)
        remember_take(root,q["seen"],ns,e["views"],evidence,r)
        if result=="pass" or "space" in e:
            angles=space_evidence(root,e,evidence,q,ns)
            # A single four-pane video or static frame may document both checks.
            if {evidence[n] for n in angles}!={evidence[n] for n in e["views"]}:
                remember_take(root,q["seen"],ns,angles,evidence,r)
    else:
        need(not e.get("proof") and not e.get("views") and not e.get("space"),
             "无法判断时只记原因与恢复条件，真实故障走排查")
    if "adjust" in e:
        need(result=="retry" and not q["repair"],"只在正常独播试做再试时调整设计")
        change=obj(e["adjust"],"本轮调整")
        need(set(change.get("roles",{}))<={ns} and
             set(change.get("cues",{}))<=set(p.get("layout",{}).get(ns,{}).get("cues",{})),
             "独播期间只能调整当前系统的职责与投放")
        def outside():
            return {k:(v,p["visual_layers"][k],p["layer_intents"][k])
                    for k,v in p.get("layer_systems",{}).items() if v!=ns}
        other=outside()
        adjust_plan(p,e)
        need(outside()==other,"独播中禁止重排其他系统的视觉层")
        p["read"]=list(dict.fromkeys(p["read"]+unique_names(e.get("read",[]),"本轮补读")))
        p["hashes"]=rule_hashes(p)
    if "reference_check" in e:
        need(not q["repair"] and "adjust" not in e,"原片补查不能用于修复或调整设计")
        verify_reference(p,e,ns)
        p["read"]=list(dict.fromkeys(p["read"]+unique_names(e.get("read",[]),"本轮补读")))
        p["hashes"]=rule_hashes(p)
    if result=="retry" and p["motion"]!=["static"]:
        q.setdefault("prior_try",{})[ns]=e["views"]
    if result=="pass":
        previous=q.get("prior_try",{}).pop(ns,None)
        if previous or "compare" in e:check_comparison(root,e,evidence,previous)
        check_emitter_takes(root,p,ns,r,q,evidence,set(e["views"])|set(angles))
        q["passed"].append(q["pending"].pop(0))
    q.update(result=result,ticket=uuid.uuid4().hex if q["pending"] else None)
    return commit(root,state,"solo:"+result,"review",evidence)

def revisit(root,state,e,evidence):
    q=state["solo"]
    need(state["phase"]=="review" and not q["pending"] and e.get("batch")==state["batch"],
         "合播回修需本批所有独播通过，且还未提交阶段验收")
    affected=unique_names(e.get("systems"),"受影响的 NS")
    need(affected and set(affected)<=set(q["passed"]),"只允许重验本批已通过的系统")
    word(e.get("reason"),"合播发现的问题和影响范围")
    q["pending"]=[n for n in q["order"] if n in affected]
    q["passed"]=[n for n in q["passed"] if n not in affected]
    q.update(result="revisit",ticket=uuid.uuid4().hex)
    return commit(root,state,"revisit","review",evidence)

def submit(path):
    path=Path(path).absolute()
    root=folder(path.parent)
    need(path.parent.resolve()==path.parent and path.resolve()==path,"请使用本地工序记录的实际路径")
    e=read_file(data_path(root,path.name))
    state=load(root)
    phase=state["phase"]
    action=word(e.get("step"),"step")
    if "reference_check" in e:
        need((action=="iterate" or (action=="solo" and e.get("result")=="retry")) and "adjust" not in e,
             "原片新增观察仅限整批试做或当前系统独播再试，不能同时改设计")
    evidence={path.name:fingerprint(path)}
    def record(key):
        name=word(e.get(key),key)
        need(name!=path.name,"操作说明不能充当现场证据")
        p=data_path(root,name)
        raw=read_file(p)
        actual=raw.get("target",raw.get("asset"))
        need(actual==e.get("target"),"证据与本次目标不一致")
        need(len(raw)>1 and bool(set(raw)-{"target","asset"}),"只有目标名，缺少实际读回内容")
        evidence[name]=fingerprint(p)
        return raw
    if action=="start":
        need(phase=="start","已有工序记录，先查状态，不能清空重来")
        state["plan"]=p=plan_for(e)
        r=record("before")
        need("batch" not in r,"开工基线不得带旧批次")
        p["before_digest"]=digest(r)
        if not p["systems"]:obj(r.get("state"),"非 Niagara 资产的实际状态")
        if p.get("local_owner"):
            p["prior_inputs"]=local_inputs(p,r)
        if p["scope"]=="local" and "curve" in p["motion"]:
            baseline=obj(r.get("curve"),"局部曲线原始回读")
            need(baseline.get("control")==p["primary"][0],"曲线必须指向唯一返修项")
            p["prior_curve"]=curve_segment(r,baseline)
        need(snapshot(r),"缺少写入前实际状态")
        need(r.get("conflict") is False,"必须先确认写入冲突已排除")
        word(e.get("context"),"实际工程及可写范围")
        return commit(root,state,action,"local" if p["scope"]=="local" else "main",evidence)
    match(state,e.get("target"))
    p=state["plan"]
    after_main=phase=="details" and not p.get("extras")
    if action=="solo":
        return solo_review(root,state,e,evidence,record)
    if action=="revisit":
        need(phase=="review","当前不在批内合播阶段")
        return revisit(root,state,e,evidence)
    if phase=="review" and action in ("main","finish","iterate"):
        need(not state.get("current_system"),"本批次尚未逐个独播通过，当前为 "+str(state.get("current_system")))
    if action=="error":
        need(phase=="review" or after_main,"当前没有待核对的写入")
        word(e.get("symptom"),"失败现象")
        return commit(root,state,action,"blocked",evidence)
    if action=="inspect":
        need(phase in ("blocked","review") or after_main,"无待排查写入")
        after=record("after")
        need(after.get("batch")==state["batch"],"异常后的回读与当前写入批次不符")
        if not p["systems"] and not p.get("additional_systems"):obj(after.get("state"),"非 Niagara 资产的实际状态")
        need(snapshot(after),"缺少异常后的实际状态")
        need(after.get("conflict") is False,"排查后必须重新确认没有写入冲突")
        for k in ("delta","repair_only"):
            word(e.get(k),k)
        return commit(root,state,action,"repair",evidence)
    if action=="iterate":
        need((phase=="review" or after_main) and not (phase=="review" and state["solo"]["repair"])
             and state.get("task") in ("main","details","local"),
             "只能基于本轮已试做的有效批次继续")
        return iterate(root,state,e,record("proof"),evidence)
    need(action in ("main","finish"),"未知 step")
    if action=="main":
        need(phase=="review" and state["task"]=="main","当前不允许确认主体")
    else:
        need((phase=="review" and state["task"] in ("details","local")) or
             (phase=="details" and not p.get("extras") and e.get("no_more_changes") is True),
             "没有通过主体检查或未核对当前写入，不能报完成")
    r=record("proof")
    need(r.get("batch")==state["batch"] and state["batch"],"回读与当前写入批次不符")
    complete=action=="finish"
    if complete and "main_digest" in p:
        need(digest(r)!=p["main_digest"] and e["proof"]!=p["main_proof"],
             "必须提供独立的保存重开回读，不得复用主层证据")
    if not complete:
        p["main_digest"]=digest(r)
        p["main_proof"]=word(e["proof"],"主层回读")
    expected=list(p["systems"])
    if complete:
        expected+=p.get("additional_systems",[])
    faults=[]
    allowed=set(p["primary"]+p["optional"])
    if complete:allowed.update(p.get("extras",[]))
    changes=r.get("changed")
    if isinstance(changes,list) and any(isinstance(item,str) and item.strip() not in allowed for item in changes):
        faults.append("出现阶段外写入，须先核查实际变更")
    try:
        checked=verify_systems(r,expected,e)
        if complete:trial_findings(p,r)
        check_inventory(p,r,expected,state["solo"].get("manifests",{}))
    except Stop as ex:
        faults.append(str(ex))
    if e.get("matched") is False:
        faults.append("观察结果未达到当前标准")
    if p["motion"]!=["static"] and isinstance(e.get("look"),dict):
        verdict=e["look"].get("verdict")
        if verdict in ("missing","weak","wrong"):
            faults.append("视觉验收仍有缺失、偏弱或误判，先排查并返修复验")
    if r.get("protected_ok") is False:
        faults.append("受保护项发生变化")
    if r.get("bindings_ok") is False:
        faults.append("绑定核对未通过")
    if r.get("conflict") is True:
        faults.append("发现写入冲突")
    if p["scope"]=="local" and r.get("structure_unchanged") is False:
        faults.append("局部调整改变了结构")
    if r.get("unexpected_changes"):
        faults.append("发现计划外改动")
    if faults:
        commit(root,state,"unsafe_readback","blocked",evidence,faults=faults,
               task=state["task"] if phase=="review" else "main")
        raise Stop("、".join(faults))
    need(digest({k:v for k,v in r.items() if k!="batch"})!=p["before_digest"],"写入前证据不能代替本批回读")
    need(e.get("matched") is True,"未判断画面是否符合该阶段的目标")
    if complete:
        need(r.get("saved") is True,"缺少指定资产已保存的回读")
        need(r.get("reopened") is True,"必须保存后重开核验，未重开不得完成")
    touched=unique_names(r.get("changed"),"changed")
    need(touched,"缺少本次真实变更清单")
    need(set(touched)<=allowed and allowed-set(p["optional"])<=set(touched),"漏改必交项或变更超过授权范围")
    skipped=r.get("skipped",{})
    need(isinstance(skipped,dict) and set(skipped)==allowed-set(touched),"未改动的可选项须在 skipped 写明取舍")
    for k,why in skipped.items():word(why,k+" 未采用的理由")
    if p.get("local_owner"):check_inputs(p,r,touched)
    if not complete:
        extras=unique_names(e.get("extras",[]),"extras")
        need(not (set(extras)&allowed),"按层或输入列出辅助项，禁止复用主层标识")
        if extras:word(e.get("reason"),"补层依据")
        new_ns=unique_names(e.get("additional_systems",[]),"additional_systems")
        need((not new_ns or extras) and not (set(new_ns)&set(expected)),"辅助系统必须与新增项匹配")
        additions=e.get("extra_plan",{})
        need(isinstance(additions,dict) and set(additions)==set(extras),"须逐项核对辅助项的依据、驱动与退出")
        for key in extras:
            values=obj(additions[key],key+" 辅助项的说明")
            for attr in ("gap","driver","exit"):
                word(values.get(attr), key+" "+attr)
        p["extra_plan"]=additions
        p["extras"]=extras
        p["additional_systems"]=new_ns
        extra = plan_events(e.get("extra_events",{}), new_ns, p["deliver"] in ("sequence","shot"))
        current = p["layout"]
        old_cues = {cue for row in current.values() for cue in row["cues"]}
        old_events = {row["event"] for row in current.values()}
        for row in extra.values():
            need(row["event"] not in old_events, "同一事件的辅助层先在原 NS 分发射器")
            need(not old_cues.intersection(row["cues"]), "辅助投放 ID 与主层重复")
        current.update(extra)
        if new_ns and not p["systems"]:
            p["read"]=list(dict.fromkeys(p["read"]+unique_names(e.get("read",[]),"新增 NS 补读")))
            p["hashes"]=rule_hashes(p)
        if "extra_sweep_cues" in e:
            group = unique_names(e["extra_sweep_cues"], "extra_sweep_cues")
            groups = [set(row["cues"]) for row in extra.values()]
            need("sweep" in p["motion"] and group and
                 set(group) == set().union(*(g for g in groups if g.intersection(group))),
                 "新增单程投放必须覆盖对应新增系统，未登记的运动先重做拆解")
            p.setdefault("sweep_cues", []).extend(group)
            sweep_intents(p,e,group,"extra_sweep_intent")
    if not expected:
        obj(r.get("state"),"非 Niagara 资产的实际状态")
    need(r.get("protected_ok") is True,"未核对受保护项")
    need(r.get("bindings_ok") is True,"未核对绑定和实际输入")
    if p["scope"]=="local":
        need(r.get("structure_unchanged") is True,"局部调整不得新增层或改结构")
    word(e.get("observed"),"看到了什么")
    word(e.get("control"),"可以继续调节的入口")
    check_motion(p,e)
    if "prior_curve" in p:local_curve(p,r,e)
    movie=composite_visual(root,state,e,evidence,expected)
    check_specialties(p,e,evidence,movie)
    if p["motion"]!=["static"]:
        verdict=check_look(p,e)
        prior=p.pop("prior_trial",None)
        if prior or verdict=="rechecked" or "compare" in e:
            check_comparison(root,e,evidence,prior,p)
    check_production(p,r,expected,complete)
    if complete:
        word(e.get("handoff"),"本次改动、人工决定和美术调整入口")
        if p["deliver"]=="shot":
            word(e.get("playback"),"目标机位实际回放区间和结果")
            need(r.get("played") is True,"缺少完整回放记录")
            need(movie,"整镜交付必须有对应的实际渲染视频")
            full_playback(p,r,movie)
            check_shot_cues(p,e,r,evidence)
            first,last=p["shot"]["range"]
            if first==last and p["motion"]!=["static"] and p["scope"]=="local":
                # Local work has no main pass from which to verify the surrounding motion.
                others={evidence[name] for name in e["views"]}-{r["decoded"]["sha256"]}
                need(others & movie or len(others)>=2,"单帧局部成片还须附独立动态预览，核实相邻变化")
        if "loop" in p["motion"]:
            check_loop(e,r,evidence)
    return commit(root,state,action,"done" if complete else "details",evidence,checked=checked)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("catalog")
    sub.add_parser("route").add_argument("event")
    sub.add_parser("submit").add_argument("event")
    sub.add_parser("status").add_argument("run")
    for k in ("claim","require"):
        s=sub.add_parser(k)
        s.add_argument("run")
        s.add_argument("phase")
        s.add_argument("target")
    args=parser.parse_args()
    if args.command=="catalog":
        result=CATALOG
    elif args.command=="route":
        result=plan_for(read_file(Path(args.event)),preview=True)
    elif args.command=="submit":
        result=submit(args.event)
    elif args.command=="claim":
        result=claim(args.run,args.phase,args.target)
    else:
        result=load(folder(args.run)) if args.command=="status" else require(args.run,args.phase,args.target)
        result={**{k:v for k,v in result.items() if k in ("seq","phase","task","plan","event","faults","batch")},
                **solo_status(result)}
    print(dump(result))

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,Stop,TypeError,KeyError) as error:
        print("STOP "+str(error),file=sys.stderr)
        sys.exit(2)
