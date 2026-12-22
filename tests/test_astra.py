"""Offline regression checks with synthetic records. Nothing here is a UE capture or user approval.
Run from the verification bundle with python -B tests/test_astra.py -v.
"""
import hashlib
import json
from pathlib import Path
from copy import deepcopy
import tempfile
import runpy
import unittest
import types

root = Path(__file__).resolve().parents[1]
pkg = root / "Unreal-VFX-skill" / "skills"
scripts=pkg/"unreal-vfx"/"scripts"
gate=types.SimpleNamespace(**runpy.run_path(str(scripts/"workflow_gate.py")))
pattern=types.SimpleNamespace(**runpy.run_path(str(scripts/"fx_pattern.py")))
png=types.SimpleNamespace(**runpy.run_path(str(scripts/"vfx_tex.py")))
ARC="/Game/FX/NS_Ink.NS_Ink"
RING="/Game/FX/NS_Ring.NS_Ring"
OWNER="/Game/FX/MI_Ink.MI_Ink"


def cue(anchor,position,a,b):
    return dict(anchor=anchor, pose=position, frames=[a,b])


def sequence():
    return dict(step="start",target="TEST-ONLY",scope="new",deliver="sequence",approach="creative",
        invocation=dict(authorized=True,source="synthetic unit test fixture"),
        goal="两次弧光之后独立波纹",keep="既有相机和关卡",criterion="各自起播且主笔只走一次",
        basis="测试夹具的时间与位置",asset_plan="独立主笔与波面",material="existing",
        context="pure offline synthetic fixture",primary=["InkBody","InkVeins","Ring","Bindings"],
        systems=[ARC,RING],sequence="/Fake/Time",stage="灰底固定机位",
        motion=["surface","sweep"],sweep_cues=["A1","A2"],
        layer_intents={"墨弧/笔腹":"flow","墨弧/背潮":"change","墨弧/飞白":"flow"},
        visual_layers={"墨弧/笔腹":"弯钩沿中景弧线流过，由 InkBody 进度推进",
                       "墨弧/背潮":"后侧宽面稍晚掠过，调 InkBody 的背潮相位",
                       "墨弧/飞白":"近侧细丝切过弯钩，独立调 InkVeins 的收尖时间"},
        specialties={"element-shape":"展开墨笔与负形","fx-trail":"顺向掠过","fx-wave":"向外推进的波前"},
        geometry={"弧带":dict(kind="carrier",action="build",reason="承载内纹"),
                  "原有角色":dict(kind="external",action="anchor",reason="仅借用空间位置")},
        events={"墨弧":dict(system=ARC,roles=["墨腹","飞白"],
                           cues={"A1":cue("Origin","左侧 25cm",2,5),"A2":cue("Wing","右侧 36cm",8,11)}),
                "波纹":dict(system=RING,roles=["扩散"],cues={"P":cue("Ground","贴地向上",12,15)})},
        before="baseline.json")


def asset():
    e=sequence()
    for key in ("sequence","stage","sweep_cues","visual_layers","layer_intents"):
        e.pop(key)
    e.update(deliver="asset",primary=["InkBody"],motion=["static"],systems=[ARC],geometry={},
             events={"墨弧":dict(system=ARC,roles=["墨腹"])},
             specialties={"element-shape":"静态骨干","fx-form":"校正形状"})
    return e


def rig():
    e=asset()
    e.update(motion=["model"],geometry={"花":dict(kind="special",action="dcc-rig",
             reason="多个固定支点开合",decision="模拟测试中的逐件决定，允许整花骨骼")},
             models={"花":dict(kind="jointed",driver="dcc-rig",source="test-only.blend")})
    return e


def local(*primary,**fields):
    e=asset()
    del e["geometry"],e["events"]
    e.update(scope="local",primary=list(primary),**fields)
    return e


def owner_snapshot(width,opacity):
    return dict(local_owner=OWNER,inputs=dict(Width=width,Opacity=opacity,Tint=[1,0.8,0.5]))


def segment(offset):
    return dict(control="InkWidth",axis="X",time_source="sequence frames",interpolation="Cubic",
                keys=[[offset,0],[offset+10,10],[offset+15,15]],span=[offset,offset+10],
                inside=[[offset+2,2],[offset+7,7]],tangents=dict(leave=1,arrive=1,unit="cm/frame"))


def routed_docs(e):
    route=gate.plan_for(e,True)
    return set(route["required"])|set(route["recommended"])


def resolved(e):
    e=deepcopy(e)
    e["read"]=gate.plan_for(e,True)["required"]
    return gate.plan_for(e)


def compiled_ns():
    return {"compile":dict(aggregateStatus="UpToDate",bIsCompiling=False,bIsStale=False,bHasErrors=False),
            "issues":dict(numErrors=0,numWarnings=0)}


def space_fixture(base,ticket,mode="quad"):
    """Synthetic spatial evidence stays separate from same-view temporal samples."""
    def capture(key):
        path=base/("space-%s-%s.png"%(ticket,key))
        if not path.exists():
            pattern.save_mask(path,8,8,hashlib.sha512(path.name.encode()).digest())
        return path.name
    space=dict(mode=mode,basis="模拟原点 O，正向 +X、侧向 +Y、上方 +Z",
               at="模拟同一触发后 F3 对齐主形",restored=True,
               findings=dict(front="模拟正视中心留白",top="模拟俯视弧面向前",
                             side="模拟正侧底缘没有穿地"))
    if mode=="quad":
        space.update(frame=capture("quad"),panels=["perspective","front","top","side"])
    else:
        space.update(reason="模拟检测到只有一个可用视口，按同一触发逐次顺播",
                     files={k:capture(k) for k in ("front","top","side")})
    return space


def inventory(p,ns):
    names=p.get("layout",{}).get(ns,{}).get("roles",["局部"])
    roles={role:"E_"+role for role in names}
    if ns==ARC and "InkWisp" in p.get("extras",[]):
        roles["尾痕"]="E_InkWisp"
    emitters={}
    for i,eid in enumerate(roles.values()):
        particle="general"
        if ns==ARC and "detach" in p["motion"] and i==len(roles)-1:particle="detach"
        mode="steady" if "static" in p["motion"] else "change"
        if ns==ARC and "sweep" in p["motion"]:mode=next(iter(p["sweep_intent"].values()))
        layers={eid:dict(mode=mode,control="年龄与轮廓")}
        if ns==ARC and i==0 and p.get("layer_intents"):
            layers={k:dict(mode=m,control="模拟年龄与局部输入"+k) for k,m in p["layer_intents"].items()}
            if len(names)>1:layers.pop("墨弧/飞白",None)
        if ns==ARC and i==1 and "墨弧/飞白" in p.get("layer_intents",{}):
            layers={"墨弧/飞白":dict(mode=p["layer_intents"]["墨弧/飞白"],control="内纹偏移")}
        if ns==ARC and i==0:
            if "sweep" in p["motion"]:next(iter(layers.values()))["stroke"]=True
            for item in layers.values():item["slot"]="0:0"
            slot=dict(mesh="/Game/SM_Arc",expected=OWNER,bound=OWNER,effective=OWNER,source="override")
            renderer=dict(kind="mesh",override=True,slots={"0:0":slot},layers=layers)
        else:
            renderer=dict(kind="sprite",material="/Game/MI_Sprite",layers=layers)
        emitters[eid]=dict(renderers={"R0":renderer},particles=particle)
    return roles,emitters


def trace(views):
    return [[5,views[0],"模拟亮边从左尖显出"],[8,views[-1],"模拟末段只剩右侧细线"]]


def comparison(prior,views):
    return dict(before=[5,prior[0],"Cam"],after=[5,views[0],"Cam"],variable="模拟相位",
                prediction="若为遮罩则断口随之移动",finding="尖端后移",tradeoff="留白仍在")


def emitter_fixture(base,ticket,emitters,static):
    reviews={}
    for i,(eid,spec) in enumerate(emitters.items()):
        key=ticket+"-E"+str(i)
        take=dict(space=space_fixture(base,key),views=[],isolated=True,restored=True,
                  playback="static" if static else "continuous",perspective="模拟主层可辨",layers={})
        for j in range(1 if static else 2):
            path=base/("track-%s-%d.png"%(key,j))
            if not path.exists():
                pattern.save_mask(path,8,8,hashlib.sha512(path.name.encode()).digest())
            take["views"].append(path.name)
        if not static:take["trace"]=trace(take["views"])
        for rid,row in spec["renderers"].items():
            take["layers"][rid]={}
            for name,layer in row["layers"].items():
                mode=layer["mode"]
                sample=dict(mode=mode,result="模拟形状 "+name)
                if mode in ("steady","geometry"):sample["reason"]="保留稳定的轮廓"
                else:
                    sample.update(times=[.1,.3],reference="弧顶",before="弧顶左侧",after="弧顶右侧")
                    if mode in ("flow","hybrid"):sample.update(relative=True,landmark="随形缺口"+name)
                    if mode in ("reveal","hybrid"):sample["fixed"]="纹章相对中点稳定"
                    if mode=="change":sample["signal"]="动态侵蚀强度"
                take["layers"][rid][name]=sample
        if spec["particles"]!="general":
            take["particle_test"]=dict(form="片状",spawn="沿原方向取点",source_test="源转向后分离",
                                       tail="停发后旧点继续离开",follows=spec["particles"]=="attached")
        reviews[eid]=take
    return reviews


def solo_fixture(base,state,result="pass"):
    """Create synthetic evidence only for the active ticket. No UE or artist judgement."""
    p=state["plan"]
    ticket=state["ticket"]
    ns=state["current_system"]
    event=dict(step="solo",target=p["target"],system=ns,ticket=ticket,result=result)
    if result=="unverified":
        event.update(observed="模拟取帧失败，无法确定运动方向",decision="保留现状，检查时间源后重新采集")
        return event,None
    if result=="retry":
        event.update(observed="模拟停发后尾痕同时消失",decision="延长已离体尾痕寿命，再次独播")
    else:
        event.update(observed="模拟目标距离下主轮廓可辨",decision="保留轮廓和留白，满足当前用途")
        event["space"]=space_fixture(base,ticket)
    static=p["motion"]==["static"]
    proof=dict(target=p["target"],batch=state["batch"],ticket=ticket,systems={ns:compiled_ns()},
               conflict=False,protected_ok=True,bindings_ok=True,isolated=True,
               playback="static" if static else "continuous")
    event["views"]=[]
    for i in range(1 if static else 2):
        path=base/("solo-%s-%d.png"%(ticket,i))
        if not path.exists():
            pattern.save_mask(path,8,8,hashlib.sha512(path.name.encode()).digest())
        event["views"].append(path.name)
    prior=state.get("solo",{}).get("prior_try",{}).get(ns) or state.get("compare_to")
    if result=="pass" and prior:event["compare"]=comparison(prior,event["views"])
    roles,emitters=inventory(p,ns)
    proof["systems"][ns]["emitters"]=emitters
    if p["scope"]!="local":proof["emitter_roles"]={ns:roles}
    if result=="pass":proof["emitter_review"]=emitter_fixture(base,ticket,emitters,static)
    return event,proof


def readback(p,batch,finish=False):
    raw=dict(target=p["target"],batch=batch,protected_ok=True,bindings_ok=True,
             changed=p["primary"]+(p.get("extras",[]) if finish else []),
             systems={},emitter_roles={},shot_bindings={},proof_round=2 if finish else 1)
    if finish:
        raw.update(saved=True,reopened=True)
    if p["deliver"]!="asset":
        raw.update(played=True,sequence=p["sequence"],stage=p["stage"],stage_unchanged=True,
                   sequence_review="模拟记录，独立、合播、回拖及余尾")
    if p["scope"]=="local":
        raw.update(structure_unchanged=True)
    if "visual_layers" in p:
        raw["layer_review"]={k:k+" simulated mute and restore" for k in p["visual_layers"]}
    for ns in p["systems"]+(p.get("additional_systems",[]) if finish else []):
        roles,emitters=inventory(p,ns)
        raw["systems"][ns]=dict(compiled_ns(),emitters=emitters)
        if p["scope"]=="local":
            continue
        layout=p["layout"][ns]
        raw["emitter_roles"][ns]=roles
        rows=[]
        for key, item in layout["cues"].items():
            rows.append(dict(**item,cue=key,actor="test.actor."+key,component="test.child."+key,
                             auto_activate=False,single_start=True,activation="mock cycle",life_cycle="mock interval",
                             placement_ok=True,tail="模拟收尾"))
        raw["shot_bindings"][ns]=rows
    if "sweep" in p["motion"] and finish:
        def sweep(k):
            return dict(mode="flow",landmark=k+" 弯钩从起端移过弧顶直至末端",
                        input=k+" age",enter=k+" enter",middle=k+" center",exit=k+" leave",
                        replay=k+" restart",passes=1,wrap=False)
        raw["sweep_check"]=({k:sweep(k) for k in p["sweep_cues"]}
                            if p.get("sweep_cues") else sweep("test"))
    if p.get("models"):
        raw["model_checks"]={"花":dict(driver="dcc-rig",per_piece_keys=False,unit="测试整件",
                   mesh="SK",skeleton="Rig",animation="Take",playback="mock track",
                   source_file="test-only.blend",export_file="test-only.fbx")}
    return raw


class Cases(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work=Path(self.tmp.name).resolve()
        self.idx=0

    def put(self,data,name=None):
        self.idx+=1
        path=self.work/(name or ("fixture%02d.json"%self.idx))
        path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf8")
        return path

    def fresh_run(self):
        # A rejected readback may block its run. Give each case a separate history.
        self.work=Path(tempfile.mkdtemp(dir=self.tmp.name)).resolve()

    def start(self,e,baseline=None):
        before=dict(target=e["target"],state={"test":"blank"},conflict=False)
        before.update(baseline or {})
        self.put(before,e["before"])
        preview=gate.plan_for(e,True)
        self.assertFalse(preview["write_permit"])
        e["read"]=preview["required"]
        self.assertFalse(list(self.work.glob(".gate-*")))
        return gate.submit(self.put(e))

    def solo(self,result="pass",event=None,proof=None,state=None):
        e,r=solo_fixture(self.work,state or gate.load(self.work),result)
        if r is not None:
            if proof:r.update(proof)
            e["proof"]=self.put(r).name
        if event:e.update(event)
        return gate.submit(self.put(e))

    def review_all(self,state=None):
        # Keep legacy acceptance/iteration tests focused on their original checks.
        state=state or gate.load(self.work)
        seen=[]
        while state["phase"]=="review" and state.get("current_system"):
            self.assertNotIn(state["current_system"],seen)
            seen.append(state["current_system"])
            try:
                state=dict(self.solo(state=state),plan=state["plan"])
            except gate.Stop as exc:
                self.fail("Unexpected solo fixture rejection: "+str(exc))
            self.assertEqual(state["phase"],"review")
        return seen

    def send(self,done=False,mutate=None,add=False,edit_event=None,auto_solo=True):
        state=gate.load(self.work)
        if auto_solo:self.review_all(state)
        p=state["plan"]
        proof=readback(p,state["batch"],done)
        if mutate:
            mutate(proof)
        views=[]
        for v in (0,1):
            path=self.work/("test%02d-%d.png"%(self.idx,v))
            pattern.save_mask(path,8,8,bytes([v*90+5])*64)
            views.append(path.name)
        e=dict(step="finish" if done else "main",target=p["target"],proof=self.put(proof).name,
               views=views,observed="unit test observation",matched=True,control="test control",
               checks={k:k+" test" for k in p["motion"]},
               specialties={s:dict(control="test input",at="5f",result=s+" fixture",view=views[0])
                            for s in p["specialties"]})
        if p["motion"]!=["static"]:
            for item in e["specialties"].values():item["trace"]=trace(views)
            e["look"]=dict(mode="self",source="simulated unblinded test",focus=next(iter(p["specialties"])),
                           frame=5,saw="尖端先出",delta="符合留白意图",verdict="keep")
            if p.get("prior_trial"):e["compare"]=comparison(p["prior_trial"],views)
        if done:
            e.update(handoff="end fixture",no_more_changes=True)
        else:
            e.update(extras=[],extra_plan={},reason="test has no missing layer")
            if add=="same":
                e.update(extras=["InkWisp"],extra_plan={"InkWisp":dict(
                    gap="末端欠一笔薄痕",driver="原墨弧内的独立寿命",exit="出弧前消散")})
            elif add:
                e.update(extras=["NewPulse"],extra_plan={"NewPulse":dict(gap="test gap",driver="curve",exit="fade")},
                    additional_systems=["/Game/NS_X"],extra_events={"补光":dict(
                        system="/Game/NS_X",roles=["粒光"],cues={"X1":cue("O","上方",2,6)})})
        if edit_event:
            edit_event(e)
        return gate.submit(self.put(e))

# Astra 9. All proofs below come from synthetic records, never from UE.
    def test_emitter_companion_motion_cannot_replace_main_stroke(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        layers=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["layers"]
        del layers["墨弧/笔腹"]["stroke"]
        with self.assertRaisesRegex(gate.Stop,"主纹流动"):self.solo(proof=r)

    def test_emitter_planned_layer_cannot_disappear_with_its_take(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        del r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["layers"]["墨弧/背潮"]
        del r["emitter_review"]["E_墨腹"]["layers"]["R0"]["墨弧/背潮"]
        with self.assertRaisesRegex(gate.Stop,"计划层漏验"):self.solo(proof=r)

    def test_emitter_local_static_edit_still_requires_moving_layer_evidence(self):
        self.begin_solo(asset())
        _,r=solo_fixture(self.work,gate.load(self.work))
        layers=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["layers"]
        layers["E_墨腹"]["mode"]="flow"
        take=r["emitter_review"]["E_墨腹"]
        take["layers"]["R0"]["E_墨腹"].update(mode="flow",times=[.1,.6],reference="弧顶",
            before="左侧",after="右侧",relative=True,landmark="折钩")
        with self.assertRaisesRegex(gate.Stop,"连续播放"):self.solo(proof=r)
        take["playback"]="continuous"
        with self.assertRaises(gate.Stop):self.solo(proof=r)

    def test_emitter_distinct_filename_cannot_reuse_full_system_frame(self):
        self.begin_solo()
        ev,r=solo_fixture(self.work,gate.load(self.work))
        path=self.work/"duplicate.png"
        path.write_bytes((self.work/ev["views"][0]).read_bytes())
        r["emitter_review"]["E_墨腹"]["views"][0]=path.name
        with self.assertRaisesRegex(gate.Stop,"独立采集"):self.solo(proof=r)

    def test_emitter_allow_identical_independent_single_layer_recapture(self):
        self.begin_solo(asset())
        ev,r=solo_fixture(self.work,gate.load(self.work))
        path=self.work/"second-take.png"
        pattern.save_mask(path,8,8,hashlib.sha512(ev["views"][0].encode()).digest())
        take=r["emitter_review"]["E_墨腹"]
        take["views"]=[path.name]
        with self.assertRaisesRegex(gate.Stop,"复采"):self.solo(proof=r)
        take["recapture"]="模拟独立采集第二次，同机位同帧只有一个可见发射器"
        self.assertEqual(self.solo(proof=r)["remaining"],0)

    def test_emitter_retry_invalid_override_is_blocking(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work),"retry")
        r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["override"]=False
        with self.assertRaisesRegex(gate.Stop,"材质重载"):self.solo("retry",proof=r)
        self.assertEqual(gate.load(self.work)["phase"],"blocked")

    def test_emitter_missing_detachment_stops_last_system(self):
        e=asset()
        e.update(motion=["detach"])
        e["specialties"]["fx-breakup"]="离体"
        self.begin_solo(e)
        _,r=solo_fixture(self.work,gate.load(self.work))
        r["systems"][ARC]["emitters"]["E_墨腹"]["particles"]="general"
        del r["emitter_review"]["E_墨腹"]["particle_test"]
        with self.assertRaisesRegex(gate.Stop,"离体粒子层"):self.solo(proof=r)


    def test_emitter_guide_routed_only_for_real_systems(self):
        route=gate.plan_for(sequence(),True)
        self.assertEqual(route["emitter_guide"],"workflow/emitter-review")
        self.assertIn(route["emitter_guide"],route["required"])
        self.assertNotIn(route["emitter_guide"],routed_docs(dict(asset(),systems=[],events={},no_ns="只做静态贴图")))
        self.assertEqual(self.begin_solo()["emitter_guide"],route["emitter_guide"])

    def test_emitter_plan_intents_required_and_retain_on_adjust(self):
        e=sequence()
        del e["layer_intents"]["墨弧/笔腹"]
        with self.assertRaisesRegex(gate.Stop,"layer_intents"):resolved(e)
        self.begin_trial()
        p=gate.load(self.work)["plan"]
        with self.assertRaisesRegex(gate.Stop,"锁定"):
            gate.adjust_plan(p,dict(adjust=dict(visual_layers=p["visual_layers"],
                layer_intents={**p["layer_intents"],"墨弧/笔腹":"steady"})))

    def test_emitter_sweep_cannot_substitute_stationary_reveal(self):
        e=sequence()
        for val in ({"A1":"flow"},"auto",{"A1":"flow","A2":"other"}):
            with self.assertRaises(gate.Stop):resolved(dict(e,sweep_intent=val))
        p=resolved(e)
        proof=readback(p,"mock",True)
        proof["sweep_check"]["A1"].update(mode="reveal",fixed="图形停在原地")
        with self.assertRaisesRegex(gate.Stop,"单程意图"):gate.check_production(p,proof,[ARC,RING],True)
        reveal=dict(asset(),motion=["surface","sweep"],non_arc="卷轴",single_layer_reason="固定纹样",sweep_intent="reveal")
        self.begin_solo(reveal)
        self.assertEqual(self.solo()["remaining"],0)

    def test_emitter_missing_or_unlisted_roles_stop_current_item(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        for bad in [dict(emitter_roles={}),dict(emitter_roles={ARC:{"墨腹":"E_墨腹","飞白":"unknown"}}),
                    dict(systems={ARC:compiled_ns()}),dict(emitter_review={}),
                    dict(emitter_review={"E_墨腹":r["emitter_review"]["E_墨腹"]})]:
            with self.assertRaises(gate.Stop):self.solo(proof=bad)
            self.assertEqual(gate.load(self.work)["current_system"],ARC)
        self.assertEqual(self.solo()["current_system"],RING)

    def test_emitter_old_brightness_only_record_fails_without_layer_evidence(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        for take in r["emitter_review"].values():
            for item in take["layers"]["R0"].values():
                item.clear()
                item.update(mode="flow",result="关闭后画面变暗，打开后恢复")
        with self.assertRaises(gate.Stop):self.solo(proof=r)
        p=resolved(sequence())
        proof=readback(p,"mock",True)
        proof["layer_review"]=dict.fromkeys(p["visual_layers"],"关闭后变暗")
        for system in proof["systems"].values():del system["emitters"]
        with self.assertRaises(gate.Stop):gate.check_production(p,proof,[ARC,RING],True)

    def test_emitter_every_visible_emitter_needs_own_views_and_timing(self):
        self.begin_solo()
        event,r=solo_fixture(self.work,gate.load(self.work))
        takes=r["emitter_review"]
        first=takes["E_墨腹"]
        for change in [dict(isolated=False),dict(restored=False),dict(perspective=" "),
                       dict(views=first["views"][:1]),dict(playback="scrub"),dict(views=event["views"]),
                       dict(views=takes["E_飞白"]["views"]),dict(space=takes["E_飞白"]["space"]),
                       dict(space=event["space"]),dict(space=None)]:
            with self.assertRaises(gate.Stop):
                self.solo(proof={"emitter_review":dict(takes,E_墨腹=dict(first,**change))})
        self.assertEqual(self.solo()["current_system"],RING)

    def test_emitter_space_sequential_and_missing_axis(self):
        self.begin_solo()
        state=gate.load(self.work)
        _,r=solo_fixture(self.work,state)
        take=r["emitter_review"]["E_墨腹"]
        del take["space"]["findings"]["side"]
        with self.assertRaises(gate.Stop):self.solo(proof=r)
        take["space"]=space_fixture(self.work,state["ticket"]+"-iso","sequential")
        self.assertEqual(self.solo(proof=r)["current_system"],RING)

    def test_emitter_rejects_noisy_but_stationary_feature_as_flow(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        layers=r["emitter_review"]["E_墨腹"]["layers"]["R0"]
        sample=layers["墨弧/笔腹"]
        for change in [dict(landmark=""),dict(mode="reveal"),dict(relative=False),dict(times=[2,2]),
                       dict(times=[4,3]),dict(reference=" "),dict(after=sample["before"])]:
            layers["墨弧/笔腹"]=dict(sample,**change)
            with self.assertRaises(gate.Stop):self.solo(proof=r)
        layers["墨弧/笔腹"]=sample
        del layers["墨弧/背潮"]
        with self.assertRaises(gate.Stop):self.solo(proof=r)

    def test_emitter_multiple_renderers_on_one_emitter_require_coverage(self):
        self.begin_solo(asset())
        _,r=solo_fixture(self.work,gate.load(self.work))
        renders=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]
        renders["Glow"]=dict(kind="sprite",material="/Game/MI_Glow",
                             layers={"光晕":dict(mode="steady",control="单色亮区")})
        with self.assertRaises(gate.Stop):self.solo(proof=r)
        r["emitter_review"]["E_墨腹"]["layers"]["Glow"]={"光晕":dict(mode="steady",reason="衬托切面",result="保留留白")}
        self.assertEqual(self.solo(proof=r)["remaining"],0)

    def test_emitter_mesh_rejects_default_wrong_or_empty_slot(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        mesh=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]
        slot=mesh["slots"]["0:0"]
        mesh["override"]=False
        with self.assertRaisesRegex(gate.Stop,"材质重载"):self.solo(proof=r)
        mesh["override"]=True
        for change in [dict(source="default"),dict(source="user"),dict(bound=None),
                       dict(effective="/Game/MI_Unexpected"),dict(expected="None"),dict(mesh="")]:
            mesh["slots"]["0:0"]=dict(slot,**change)
            with self.assertRaises(gate.Stop):self.solo(proof=r)
        mesh["slots"]={"0:1":slot}
        with self.assertRaises(gate.Stop):self.solo(proof=r)
        mesh["slots"]={}
        with self.assertRaises(gate.Stop):self.solo(proof=r)

    def test_emitter_mesh_user_binding_and_multiple_slots(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        mesh=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]
        mesh["slots"]["0:1"]=dict(mesh["slots"]["0:0"],source="user",parameter="A1 User.Edge")
        with self.assertRaisesRegex(gate.Stop,"每个目标重载槽"):self.solo(proof=r)
        mesh["layers"]["墨弧/背潮"]["slot"]="0:1"
        self.assertEqual(self.solo(proof=r)["current_system"],RING)

    def test_emitter_keeps_data_source_and_checks_downstream(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        r["systems"][ARC]["emitters"]["轨迹源"]=dict(renderers={},downstream="由墨腹继承轨迹")
        r["emitter_review"]["轨迹源"]={}
        with self.assertRaises(gate.Stop):self.solo(proof=r)
        r["emitter_review"]["轨迹源"]["response"]="停发时旧轨迹未断"
        self.assertEqual(self.solo(proof=r)["current_system"],RING)

    def test_emitter_detach_must_show_old_particles_leave(self):
        e=sequence()
        e["motion"].append("detach")
        e["specialties"]["fx-breakup"]="墨点脱离后滑行"
        self.begin_solo(e)
        _,r=solo_fixture(self.work,gate.load(self.work))
        take=r["emitter_review"]["E_飞白"]
        m=take["particle_test"]
        for change in [dict(follows=True),dict(form=""),dict(spawn=""),dict(source_test=""),dict(tail="")]:
            take["particle_test"]=dict(m,**change)
            with self.assertRaises(gate.Stop):self.solo(proof=r)
        take["particle_test"]=m
        self.assertEqual(self.solo(proof=r)["current_system"],RING)
        self.solo()
        def origin(ev):ev.update(origin_source="模拟弧顶在 F4 把世界位置交给飞白")
        self.send(edit_event=origin)
        self.assertEqual(self.send(True,edit_event=origin)["phase"],"done")

    def test_emitter_attached_and_free_sprite_take_different_paths(self):
        for kind,follow in (("attached",True),("free",False)):
            self.fresh_run()
            self.begin_solo()
            _,r=solo_fixture(self.work,gate.load(self.work))
            r["systems"][ARC]["emitters"]["E_飞白"]["particles"]=kind
            take=r["emitter_review"]["E_飞白"]
            take["particle_test"]=dict(form="图集碎片",spawn="弧面",source_test="源转向时观察",
                                       tail="衰减",follows=not follow)
            with self.assertRaises(gate.Stop):self.solo(proof=r)
            take["particle_test"]["follows"]=follow
            self.assertEqual(self.solo(proof=r)["current_system"],RING)

    def test_emitter_save_reopen_wrong_binding_blocks_delivery(self):
        self.begin_solo()
        self.send()
        def lost(r):
            mesh=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]
            mesh["slots"]["0:0"].update(source="default")
        with self.assertRaises(gate.Stop):self.send(True,lost)
        self.assertEqual(gate.load(self.work)["phase"],"blocked")

    def test_emitter_drift_after_solo_needs_fresh_take(self):
        self.begin_solo()
        self.review_all()
        def swap(r):
            slot=r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["slots"]["0:0"]
            slot.update(expected="/Game/MI_B",bound="/Game/MI_B",effective="/Game/MI_B")
        with self.assertRaisesRegex(gate.Stop,"与独显"):self.send(mutate=swap,auto_solo=False)
        self.assertEqual(gate.load(self.work)["phase"],"blocked")

    def test_emitter_each_proof_remains_auditable(self):
        self.begin_solo()
        _,r=solo_fixture(self.work,gate.load(self.work))
        self.solo(proof=r)
        (self.work/r["emitter_review"]["E_飞白"]["space"]["frame"]).write_bytes(b"modified")
        with self.assertRaises(gate.Stop):gate.load(self.work)


    def test_explicit_authorization(self):
        e=asset()
        valid=e.pop("invocation")
        with self.assertRaises(gate.Stop):resolved(e)
        for bad in (dict(source=valid["source"]),dict(authorized=True),dict(valid,source=" "),
                    dict(valid,authorized=False),dict(valid,authorized=1),dict(valid,authorized="true")):
            with self.subTest(invocation=bad), self.assertRaises(gate.Stop):
                resolved(dict(e,invocation=bad))
        e["invocation"]=dict(valid,first_message=False)
        self.assertEqual(self.start(e)["phase"],"main")

    def test_read_only(self):
        for k in ("read-only","plan","audit","analysis"):
            e=asset()
            e["scope"]=k
            with self.assertRaises(gate.Stop):resolved(e)
        with self.assertRaises(gate.Stop):resolved(dict(asset(),read_only=True))

    def test_pending_lists_and_blocks(self):
        e=asset()
        e["geometry"]={key:dict(kind="special",action="pending",reason="模拟动作") for key in ("花","灵光首")}
        self.assertEqual(gate.plan_for(e,True)["ask_before_build"],["花","灵光首"])
        with self.assertRaisesRegex(gate.Stop,"花、灵光首"):self.start(e)
        self.assertFalse(list(self.work.glob(".gate-*")))

    def test_no_approval_or_generic_answer(self):
        for text in (None,"继续","待确认","自由发挥",""):
            e=rig()
            e["geometry"]["花"]["decision"]=text
            with self.assertRaises(gate.Stop):resolved(e)

    def test_choice_applies_per_object(self):
        e=rig()
        e["geometry"]["狮首"]=dict(kind="special",action="pending",reason="需要牵拉")
        self.assertEqual(gate.plan_for(e,True)["ask_before_build"],["狮首"])
        with self.assertRaises(gate.Stop):resolved(e)

    def test_pending_route_does_not_guess_driver(self):
        e=rig()
        del e["models"]
        e["geometry"]["花"]=dict(kind="special",action="pending",reason="侧面有真实开合")
        info=gate.plan_for(e,True)
        self.assertTrue(info["reroute"])
        self.assertFalse(info["write_permit"])
        self.assertEqual(info["ask_before_build"],["花"])
        with self.assertRaises(gate.Stop):resolved(e)

    def test_refuse_external_build(self):
        for action in ("build","dcc-rig","static"):
            e=sequence()
            e["geometry"]["原有角色"]["action"]=action
            with self.assertRaises(gate.Stop):resolved(e)

    def test_external_reuse_and_carrier(self):
        e=sequence()
        e["geometry"]["原有角色"]["action"]="reuse"
        self.assertFalse(gate.plan_for(e,True)["ask_before_build"])

    def test_graphic_static_or_user_deferred(self):
        for choice in ("static","reuse","graphic","defer"):
            e=rig()
            e["geometry"]["花"]["action"]=choice
            e["motion"]=["static"]
            del e["models"]
            self.assertEqual(resolved(e)["geometry"]["花"]["action"],choice)

    def test_separated_petals(self):
        e=asset()
        e.update(motion=["swarm"],geometry={"花瓣":dict(kind="carrier",action="build",reason="已真实脱离")},
                 models={"花瓣":dict(kind="rigid",driver="niagara",source="test",group="初相不同")})
        self.assertIn("model-motion",routed_docs(e))
        resolved(e)

    def test_rig_route_and_no_piece_keys(self):
        p=resolved(rig())
        proof=readback(p,"batch",True)
        gate.check_production(p,proof,[ARC],True)
        for k,v in (("animation",""),("per_piece_keys",True),("driver","niagara"),("source_file","")):
            bad=deepcopy(proof)
            bad["model_checks"]["花"][k]=v
            with self.assertRaises(gate.Stop):gate.check_production(p,bad,[ARC],True)

    def test_rig_main_before_details(self):
        self.start(rig())
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):
            self.send(False,lambda r:r["model_checks"]["花"].update(per_piece_keys=True))
        self.assertEqual(gate.load(self.work)["phase"],"review")
        self.assertEqual(self.send()["phase"],"details")
        self.assertEqual(self.send(True)["phase"],"done")

    def test_prevent_unapproved_or_partial_rig(self):
        for action in ("static","graphic","existing-rig","defer"):
            e=rig()
            e["geometry"]["花"]["action"]=action
            with self.assertRaises(gate.Stop):resolved(e)
        e=rig()
        del e["models"]
        e["motion"]=["static"]
        with self.assertRaises(gate.Stop):resolved(e)
        e=rig()
        e["models"]["花"]["driver"]="transform"
        with self.assertRaises(gate.Stop):resolved(e)

    def test_existing_rig_no_new_dcc_files(self):
        e=rig()
        e["geometry"]["花"]["action"]=e["models"]["花"]["driver"]="existing-rig"
        p=resolved(e)
        r=readback(p,"batch",True)
        row=r["model_checks"]["花"]
        row["driver"]="existing-rig"
        del row["source_file"],row["export_file"]
        gate.check_production(p,r,[ARC],True)

    def test_independent_systems(self):
        e=sequence()
        e["events"]["波纹"]["system"]=ARC
        with self.assertRaisesRegex(gate.Stop,"一个 NS"):resolved(e)

    def test_valid_repeat_and_single_ns(self):
        e=sequence()
        del e["events"]["波纹"]
        e["systems"]=[ARC]
        with self.assertRaisesRegex(gate.Stop,"one_system"):resolved(e)
        e["one_system"]="同一单效在两个位置重复"
        self.assertEqual(len(resolved(e)["layout"][ARC]["cues"]),2)
        self.assertEqual(len(resolved(asset())["layout"]),1)

    def test_plan_missing_or_duplicate_placement(self):
        for k,v in (("anchor",""),("pose",""),("frames",[2,1]),("frames",[True,4])):
            e=sequence()
            e["events"]["墨弧"]["cues"]["A2"][k]=v
            with self.assertRaises(gate.Stop):resolved(e)
        e=sequence()
        e["events"]["波纹"]["cues"]={"A1":cue("A","B",1,2)}
        with self.assertRaises(gate.Stop):resolved(e)

    def test_sweep_must_cover_repeats(self):
        for ids in (["A1"],["A2"],["A2","A1","X"],[],["A1","A1"]):
            with self.assertRaises(gate.Stop):resolved(dict(sequence(),sweep_cues=ids))

    def test_non_arc_one_shot(self):
        e=asset()
        e.update(motion=["sweep","surface"],sweep_intent="reveal",non_arc="竖向光幕从下往上",
                 single_layer_reason="保留单色剪影，外沿不加伴层")
        p=resolved(e)
        self.assertIn("surface-design",routed_docs(e))
        self.assertNotIn("surface-design",p["read"])
        r=readback(p,"batch",True)
        r["sweep_check"]=dict(mode="reveal",fixed="图案尖角相对立柱固定，由下向上逐段显露",
                              input="V",enter="F2",middle="F4",exit="F8",replay="F10",passes=1,wrap=False)
        gate.check_production(p,r,[ARC],True)
        del r["sweep_check"]["fixed"]
        with self.assertRaisesRegex(gate.Stop,"fixed"):gate.check_production(p,r,[ARC],True)

    def test_open_sweep_requires_design_or_intentional_single(self):
        e=sequence()
        del e["visual_layers"],e["layer_intents"]
        for scope,kind in (("new","named"),("new","creative"),("revise","creative")):
            draft=dict(e,scope=scope,approach=kind)
            with self.assertRaisesRegex(gate.Stop,"visual_layers"):resolved(draft)
            p=resolved(dict(draft,single_layer_reason="精简到一条连续墨线以保留大片空白"))
            self.assertNotIn("visual_layers",p)
        for kind in ("reference","standard","sketch"):
            self.assertNotIn("visual_layers",resolved(dict(e,approach=kind)))
        e["geometry"]["花"]=dict(kind="special",action="pending",reason="需整件打开")
        self.assertEqual(gate.plan_for(e,True)["ask_before_build"],["花"])

    def test_layer_plan_integrity(self):
        e=sequence()
        for layers in ({},{"甲":"墨腹"},{"甲":"墨腹","乙":" 墨腹 "},{"甲":"墨腹","乙":""}):
            with self.assertRaises(gate.Stop):resolved(dict(e,visual_layers=layers))
        with self.assertRaises(gate.Stop):resolved(dict(e,single_layer_reason="保留一笔"))
        self.assertEqual(gate.plan_for(e,True)["visual_layers"],e["visual_layers"])

    def test_layer_review_separate_from_emitters(self):
        p=resolved(sequence())
        self.assertEqual(len(p["visual_layers"]),3)
        self.assertEqual(len(p["layout"][ARC]["roles"]),2)
        for finish in (False,True):
            r=readback(p,"b",finish)
            gate.check_production(p,r,[ARC,RING],finish)
            rows=r["layer_review"]
            repeated=dict.fromkeys(rows,"关闭时该层消失，恢复后位置与亮度均回到原值")
            gate.check_production(p,dict(r,layer_review=repeated),[ARC,RING],finish)
            for bad in ({},dict(p["visual_layers"]),dict.fromkeys(rows," "),
                        dict(rows,extra="未登记"),{k:v for k,v in rows.items() if k!="墨弧/飞白"}):
                with self.assertRaises(gate.Stop):
                    gate.check_production(p,dict(r,layer_review=bad),[ARC,RING],finish)

    def test_repeated_observations_still_need_each_check(self):
        p=resolved(asset())
        event=dict(views=["frame.png"],specialties={
            key:dict(control="InkBody",at="5f",result="外轮廓完整，亮度稳定",view="frame.png")
            for key in p["specialties"]})
        gate.check_specialties(p,event)
        del event["specialties"]["fx-form"]
        with self.assertRaises(gate.Stop):gate.check_specialties(p,event)
        rows={k:dict(at=k+" at 5f",result="未见闪断",view="frame.png")
              for k in ("wrap","seek","stop","restart")}
        gate.check_loop(event,dict(loop_test=rows),{"frame.png"})
        del rows["restart"]
        with self.assertRaises(gate.Stop):gate.check_loop(event,dict(loop_test=rows),{"frame.png"})

    def test_sweep_flow_and_hybrid(self):
        p=resolved(sequence())
        r=readback(p,"b",True)
        row=r["sweep_check"]["A1"]
        for bad in (dict(mode=""),dict(landmark=""),dict(mode="hybrid"),
                    dict(mode="hybrid",fixed=row["landmark"])):
            r["sweep_check"]["A1"]=dict(row,**bad)
            with self.assertRaises(gate.Stop):gate.check_production(p,r,[ARC,RING],True)
        r["sweep_check"]["A1"]=dict(row,mode="hybrid",fixed="背后的章印相对弧顶固定，自左向右显露")
        with self.assertRaises(gate.Stop):gate.check_production(p,r,[ARC,RING],True)
        r["systems"][ARC]["emitters"]["E_墨腹"]["renderers"]["R0"]["layers"]["墨弧/笔腹"]["mode"]="hybrid"
        gate.check_production(p,r,[ARC,RING],True)

    def test_binding_and_sweep_integrity(self):
        p=resolved(sequence())
        r=readback(p,"batch",True)
        gate.check_production(p,r,[ARC,RING],True)
        for f in (
            lambda x:x["shot_bindings"][ARC].pop(),
            lambda x:x["shot_bindings"][ARC][1].update(anchor="wrong"),
            lambda x:x["shot_bindings"][ARC][1].update(frames=[8,13]),
            lambda x:x["shot_bindings"][ARC][1].update(placement_ok=False),
            lambda x:x["shot_bindings"][ARC][1].update(single_start=False),
            lambda x:x["shot_bindings"][ARC][1].update(tail=""),
            lambda x:x.update(stage_unchanged=False),
            lambda x:x.update(stage="other"),
            lambda x:x["sweep_check"].pop("A2"),
            lambda x:x["sweep_check"]["A2"].update(wrap=True),
            lambda x:x["sweep_check"]["A2"].update(passes=2),
            lambda x:x["sweep_check"]["A2"].update(middle=""),
            lambda x:x["emitter_roles"][ARC].update({"墨腹":"E_飞白"}),
        ):
            bad=deepcopy(r)
            f(bad)
            with self.assertRaises(gate.Stop):gate.check_production(p,bad,[ARC,RING],True)

    def test_complete_sequence_no_extras(self):
        self.assertEqual(self.start(sequence())["phase"],"main")
        with self.assertRaises(gate.Stop):gate.claim(self.work,"details","TEST-ONLY")
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):gate.claim(self.work,"main","TEST-ONLY")
        self.assertEqual(self.send()["phase"],"details")
        with self.assertRaises(gate.Stop):gate.claim(self.work,"details","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.send(True,lambda r:r.update(reopened=False))
        self.assertEqual(self.send(True)["phase"],"done")
        with self.assertRaises(gate.Stop):gate.claim(self.work,"main","TEST-ONLY")

    def begin_solo(self,e=None):
        start=self.start(sequence() if e is None else e)
        return gate.claim(self.work,start["phase"],"TEST-ONLY")

    def revisit(self,systems,**changes):
        event=dict(step="revisit",target="TEST-ONLY",batch=gate.load(self.work)["batch"],
                   systems=systems,reason="模拟合播时后沿遮住了下一拍的起点")
        event.update(changes)
        return gate.submit(self.put(event))

    def test_transition_preview_is_optional_with_or_without_ns(self):
        for e in (dict(asset(),motion=["other"]),
                  dict(asset(),motion=["surface"],systems=[],events={},no_ns="只做独立 MI",approach="named")):
            saved=deepcopy(e)
            route=gate.plan_for(e,True)
            advice=route["transition"]
            self.assertEqual(advice["intent"],"open")
            self.assertTrue({advice["guide"],advice["mix_guide"]}<=set(route["recommended"]))
            self.assertNotIn("fx-dissolve",route["specialties"])
            self.assertNotIn("transition",resolved(e))
            self.assertEqual(e,saved)

    def test_transition_respects_local_reference_static_and_no_material(self):
        for e in [asset(),local("Exit",motion=["surface"]),
                  dict(asset(),motion=["surface"],material="none"),
                  dict(asset(),motion=["other"],approach="reference"),
                  dict(asset(),motion=["surface"],approach="standard"),
                  dict(asset(),motion=["surface"],approach="mixed",sources=["standard","reference"])]:
            self.assertNotIn("transition",gate.plan_for(e,True))
            self.assertNotIn("transition",gate.art_focus(resolved(e),ARC,{}))
            self.assertNotIn("fx-dissolve",routed_docs(e))

    def test_transition_selected_dissolve_keeps_evidence_in_limited_tasks(self):
        for e in [local("Exit",motion=["surface"]),dict(asset(),motion=["surface"],approach="reference")]:
            e["specialties"]["fx-dissolve"]="裂纹边缘退净后又亮起"
            route=gate.plan_for(e,True)
            self.assertEqual(route["transition"]["intent"],"verify")
            self.assertIn("fx-dissolve",route["required"])
            self.assertNotIn("fx-dissolve",route["recommended"])
            self.assertIn("material-motion",routed_docs(e))
            with self.assertRaises(gate.Stop):
                gate.plan_for(dict(e,read=[v for v in route["required"] if v!="fx-dissolve"]))
            self.assertEqual(resolved(e)["primary"],e["primary"])

    def test_transition_sketch_or_mixed_only_unlocked(self):
        for e in [dict(asset(),motion=["other"],approach="sketch"),
                  dict(asset(),scope="revise",motion=["surface"],approach="mixed",sources=["reference","creative"])]:
            self.assertEqual(gate.plan_for(e,True)["transition"]["intent"],"unlocked")
            self.assertEqual(gate.art_focus(resolved(e),ARC,{})["transition"]["intent"],"unlocked")
            self.assertIn("reference-match",routed_docs(e))

    def test_transition_loop_preserves_sustained_action(self):
        e=dict(asset(),motion=["loop","surface"])
        e["specialties"]["fx-loop"]="保持无缝"
        self.assertNotIn("transition",gate.plan_for(e,True))
        e["specialties"]["fx-dissolve"]="循环内的局部退散"
        route=gate.plan_for(e,True)
        self.assertIn("接缝",route["transition"]["hint"])
        self.assertTrue({"fx-loop","fx-dissolve"}<=set(route["required"]))

    def test_transition_follows_current_sweep_and_retry_only(self):
        first=self.begin_solo()
        self.assertIn("主纹流过",first["art_focus"]["transition"]["hint"])
        hold=self.solo("unverified")
        self.assertNotIn("transition",hold["art_focus"])
        retry=self.solo("retry")
        self.assertEqual(retry["current_system"],ARC)
        self.assertIn("冻结",retry["art_focus"]["transition"]["hint"])
        second=self.solo()
        self.assertEqual(second["current_system"],RING)
        self.assertNotIn("主纹流过",second["art_focus"]["transition"]["hint"])
        self.assertNotIn("冻结",second["art_focus"]["transition"]["hint"])
        self.assertNotIn("art_focus",self.solo())

    def test_transition_no_extra_approval_or_form_for_clean_single_pass(self):
        e=dict(asset(),motion=["surface","sweep"],non_arc="平直条带",approach="named",
               single_layer_reason="有意留出一笔干净的留白")
        self.assertIn("单层",self.begin_solo(e)["art_focus"]["transition"]["hint"])
        self.assertEqual(self.solo()["remaining"],0)
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_transition_pending_and_repair_override_art_direction(self):
        e=rig()
        e["geometry"]["花"]["action"]="pending"
        del e["models"]
        route=gate.plan_for(e,True)
        self.assertFalse(route["write_permit"])
        self.assertNotIn("transition",route)
        p=resolved(sequence())
        self.assertNotIn("transition",gate.art_focus(p,ARC,{"repair":True}))
        with self.assertRaises(gate.Stop):gate.plan_for(dict(e,read_only=True),True)

    def test_space_route_and_guidance_follow_only_active_system(self):
        route=gate.plan_for(sequence(),True)
        self.assertEqual(route["view_guide"],"scene")
        self.assertIn("scene",routed_docs(sequence()))
        self.assertEqual(self.begin_solo()["view_guide"],"scene")
        self.assertEqual(self.solo()["view_guide"],"scene")
        self.assertNotIn("view_guide",self.solo())
        self.fresh_run()
        e=dict(asset(),systems=[],events={},no_ns="只改独立材质")
        self.assertNotIn("view_guide",gate.plan_for(e,True))
        self.assertNotIn("view_guide",self.begin_solo(e))

    def test_space_quad_accepts_custom_layout_in_same_solo(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        space["panels"]=["top","side","front","perspective"]
        self.assertEqual(self.solo(event=dict(space=space))["current_system"],RING)
        self.assertEqual(self.solo()["remaining"],0)
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_space_quad_must_include_four_distinct_panel_labels(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        for panels in ([],["front","top","side"],["perspective","front","top","top"],
                       ["perspective","front","top","back"],space["panels"]+["side"]):
            with self.subTest(panels=panels),self.assertRaises(gate.Stop):
                self.solo(event=dict(space=dict(space,panels=panels)))
        self.assertEqual(gate.load(self.work)["ticket"],first["ticket"])

    def test_space_requires_each_direction_and_an_observation(self):
        first=self.begin_solo()
        for mode in ("quad","sequential"):
            space=space_fixture(self.work,first["ticket"],mode)
            for key in ("front","top","side"):
                partial=dict(space["findings"])
                del partial[key]
                for findings in (partial,dict(partial,**{key:" "})):
                    with self.subTest(mode=mode,findings=findings),self.assertRaises(gate.Stop):
                        self.solo(event=dict(space=dict(space,findings=findings)))
        self.assertEqual(gate.load(self.work)["current_system"],ARC)

    def test_space_needs_basis_common_phase_and_restoration(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        for change in (dict(basis=" "),dict(at=" "),dict(restored=False),dict(restored=1),
                       dict(mode="unknown")):
            with self.subTest(change=change),self.assertRaises(gate.Stop):
                self.solo(event=dict(space=dict(space,**change)))
        self.assertEqual(gate.load(self.work)["ticket"],first["ticket"])

    def test_space_quad_media_must_be_local_and_recognized(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        for name in ("missing.png","../outside.png","baseline.json"):
            with self.subTest(name=name),self.assertRaises((OSError,gate.Stop)):
                self.solo(event=dict(space=dict(space,frame=name)))
        self.assertEqual(gate.load(self.work)["ticket"],first["ticket"])

    def test_space_static_local_cannot_skip_after_retry_or_unverified(self):
        self.begin_solo(local("InkWidth"))
        self.assertEqual(self.solo("retry")["current_system"],ARC)
        held=self.solo("unverified")
        self.assertEqual(held["current_system"],ARC)
        e,r=solo_fixture(self.work,gate.load(self.work))
        del e["space"]
        e["proof"]=self.put(r).name
        with self.assertRaises(gate.Stop):gate.submit(self.put(e))
        self.assertEqual(gate.load(self.work)["ticket"],held["ticket"])
        self.assertEqual(self.solo()["remaining"],0)

    def test_space_sequential_needs_reason_and_all_three_views(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"],"sequential")
        files=dict(space["files"])
        del files["side"]
        for change in (dict(reason=" "),dict(files=files)):
            with self.subTest(change=change),self.assertRaises(gate.Stop):
                self.solo(event=dict(space=dict(space,**change)))
        self.assertEqual(self.solo(event=dict(space=space))["current_system"],RING)

    def test_space_spatial_samples_cannot_replace_temporal_samples(self):
        first=self.begin_solo()
        event,_=solo_fixture(self.work,gate.load(self.work))
        space=space_fixture(self.work,first["ticket"],"sequential")
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(space=space,views=event["views"][:1]))
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(space=space,views=list(space["files"].values())))
        renamed=self.work/"renamed-time-sample.png"
        renamed.write_bytes((self.work/event["views"][1]).read_bytes())
        space["files"]["side"]=renamed.name
        with self.assertRaises(gate.Stop):self.solo(event=dict(space=space))
        self.assertEqual(gate.load(self.work)["ticket"],first["ticket"])

    def test_space_sequential_requires_distinct_media_per_direction(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"],"sequential")
        files=space["files"]
        duplicate=self.work/"copy-of-front.png"
        duplicate.write_bytes((self.work/files["front"]).read_bytes())
        for name in (files["front"],duplicate.name):
            with self.subTest(name=name),self.assertRaises(gate.Stop):
                self.solo(event=dict(space=dict(space,files=dict(files,top=name))))
        self.assertEqual(gate.load(self.work)["current_system"],ARC)

    def test_space_quad_cannot_be_reused_by_next_system(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        second=self.solo()
        copy=self.work/"previous-quad.png"
        copy.write_bytes((self.work/space["frame"]).read_bytes())
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(space=dict(space,frame=copy.name)),
                      proof=dict(recapture="模拟其他系统试图复用已有采集"))
        self.assertEqual(gate.load(self.work)["ticket"],second["ticket"])

    def test_space_revisit_needs_new_take_if_spatial_samples_identical(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"])
        self.review_all()
        self.revisit([ARC])
        proof=dict(recapture="模拟固定种子顺播，独立采集空间记录 take-B")
        with self.assertRaises(gate.Stop):self.solo(event=dict(space=space),proof=proof)
        path=self.work/"deterministic-quad.png"
        pattern.save_mask(path,8,8,hashlib.sha512(space["frame"].encode()).digest())
        take=dict(space,frame=path.name)
        with self.assertRaises(gate.Stop):self.solo(event=dict(space=take))
        self.assertEqual(self.solo(event=dict(space=take),proof=proof)["remaining"],0)

    def test_space_evidence_is_immutable_after_pass(self):
        for mode in ("quad","sequential"):
            with self.subTest(mode=mode):
                self.fresh_run()
                first=self.begin_solo()
                space=space_fixture(self.work,first["ticket"],mode)
                self.solo(event=dict(space=space))
                name=space["frame"] if mode=="quad" else space["files"]["side"]
                (self.work/name).write_bytes(b"changed after approval")
                with self.assertRaises(gate.Stop):gate.load(self.work)

    def test_space_sequential_old_set_rejected_even_in_new_order(self):
        first=self.begin_solo()
        space=space_fixture(self.work,first["ticket"],"sequential")
        second=self.solo(event=dict(space=space))
        files={}
        for name,src in zip(("top","side","front"),space["files"].values()):
            dst=self.work/("old-"+name+".png")
            dst.write_bytes((self.work/src).read_bytes())
            files[name]=dst.name
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(space=dict(space,files=files)))
        self.assertEqual(gate.load(self.work)["ticket"],second["ticket"])

    def test_focus_tracks_current_event_and_only_matching_sweep_cues(self):
        first=self.begin_solo()
        self.assertEqual(first["art_focus"]["event"],"墨弧")
        self.assertEqual(first["art_focus"]["roles"],["墨腹","飞白"])
        self.assertEqual(set(first["art_focus"]["sweep_cues"]),{"A1","A2"})
        self.assertEqual(gate.solo_status(gate.load(self.work))["art_focus"],first["art_focus"])
        second=self.solo()
        self.assertEqual(second["art_focus"]["event"],"波纹")
        self.assertEqual(second["art_focus"]["roles"],["扩散"])
        self.assertNotIn("sweep_cues",second["art_focus"])
        self.assertNotIn("art_focus",self.solo())

    def test_focus_follows_artist_merging_roles_in_retry(self):
        e=sequence()
        e["explore"]=dict(scope="开放墨弧笔腹与飞白的分工",roles=[ARC])
        self.begin_solo(e)
        new_roles=["同一模拟下的两种绘制"]
        response=self.solo("retry",event=dict(adjust=dict(roles={ARC:new_roles})))
        self.assertEqual(response["art_focus"]["roles"],new_roles)
        self.assertEqual(response["current_system"],ARC)
        self.assertEqual(self.review_all(),[ARC,RING])

    def test_focus_on_local_static_or_missing_ns_does_not_expand_design(self):
        for e in [local("InkWidth"),asset(),dict(asset(),systems=[],events={},no_ns="独立材质")]:
            with self.subTest(scope=e["scope"],ns=e["systems"]):
                self.fresh_run()
                response=self.begin_solo(e)
                focus=response.get("art_focus",{})
                self.assertNotIn("material_guide",focus)
                if e["scope"]=="local":self.assertNotIn("roles",focus)
                if not e["systems"]:self.assertNotIn("art_focus",response)

    def test_focus_evidence_and_repair_take_precedence(self):
        self.begin_solo()
        hold=self.solo("unverified")
        self.assertEqual(hold["art_focus"]["guide"],"workflow/solo")
        self.assertNotIn("material_guide",hold["art_focus"])
        with self.assertRaises(gate.Stop):self.solo(proof=dict(conflict=True))
        after=self.put(dict(target="TEST-ONLY",batch=hold["batch"],state={"snapshot":"mock"},conflict=False))
        gate.submit(self.put(dict(step="inspect",after=after.name,target="TEST-ONLY",
                                  delta="模拟已核实冲突",repair_only="复核既有位置")))
        repair=gate.claim(self.work,"repair","TEST-ONLY")
        self.assertEqual(repair["current_system"],ARC)
        self.assertEqual(repair["art_focus"]["guide"],"workflow/records")
        self.assertNotIn("material_guide",repair["art_focus"])

    def test_focus_for_dynamic_material_is_optional_without_surface_label(self):
        e=dict(asset(),motion=["other"])
        route=gate.plan_for(e,True)
        self.assertIn("material-motion",route["recommended"])
        self.assertNotIn("material-motion",route["required"])
        response=self.begin_solo(e)
        self.assertEqual(response["art_focus"]["material_guide"],"material-motion")
        self.fresh_run()
        e.update(material="none")
        self.assertNotIn("material_guide",self.begin_solo(e)["art_focus"])

    def test_focus_does_not_force_extra_emitters_or_per_channel_records(self):
        e=dict(asset(),motion=["surface","sweep"],non_arc="卷轴上的一道墨痕",
               single_layer_reason="有意保留单色轮廓和留白")
        response=self.begin_solo(e)
        self.assertEqual(response["art_focus"]["roles"],["墨腹"])
        self.assertEqual(self.solo()["remaining"],0)
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_one_pass_per_asset_not_per_placement(self):
        first=self.begin_solo()
        self.assertEqual(first["current_system"],ARC)
        self.assertTrue(first["ticket"])
        self.assertEqual(first["ticket"],gate.load(self.work)["ticket"])
        second=self.solo()
        self.assertEqual(second["current_system"],RING)
        self.assertEqual(second["batch"],first["batch"])
        self.assertNotEqual(second["ticket"],first["ticket"])
        end=self.solo()
        self.assertIsNone(end.get("current_system"))
        self.assertIsNone(end.get("ticket"))
        self.assertEqual(end["phase"],"review")
        with self.assertRaises(gate.Stop):self.send(True,auto_solo=False)
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_order_follows_declared_dependency_order(self):
        e=dict(sequence(),systems=[RING,ARC])
        route=gate.plan_for(e,True)
        self.assertEqual(route["solo_order"],[RING,ARC])
        self.assertIn(route["solo_guide"],route["recommended"])
        self.begin_solo(e)
        self.assertEqual(self.review_all(),[RING,ARC])

    def test_solo_cannot_skip_to_main_iteration_or_other_system(self):
        first=self.begin_solo()
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)
        with self.assertRaises(gate.Stop):self.trial(auto_solo=False)
        with self.assertRaises(gate.Stop):self.revisit([RING])
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(system=RING),proof=dict(systems={RING:compiled_ns()}))
        self.assertEqual(gate.load(self.work)["ticket"],first["ticket"])
        second=self.solo()
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)
        self.assertEqual(gate.load(self.work)["ticket"],second["ticket"])

    def test_solo_retry_and_unverified_hold_current_and_retire_tickets(self):
        first=self.begin_solo()
        failure=self.solo("retry")
        uncertain=self.solo("unverified")
        for state in (failure,uncertain):
            self.assertEqual(state["phase"],"review")
            self.assertEqual(state["current_system"],ARC)
            self.assertEqual(state["batch"],first["batch"])
        self.assertEqual(len({s["ticket"] for s in (first,failure,uncertain)}),3)
        with self.assertRaises(gate.Stop):self.solo(event=dict(ticket=first["ticket"]))
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)
        self.assertEqual(self.solo()["current_system"],RING)

    def test_solo_retry_can_adjust_only_current_open_roles_and_cues(self):
        e=sequence()
        e["explore"]=dict(scope="模拟开放两套系统的角色与第二次投放",roles=[ARC,RING],cues=["A2","P"])
        self.begin_solo(e)
        for change in (dict(roles={RING:["新波纹"]}),dict(cues={"P":dict(frames=[13,16])}),
                       dict(cues={"A1":dict(frames=[3,6])})):
            with self.subTest(change=change),self.assertRaises(gate.Stop):
                self.solo("retry",event=dict(adjust=change))
        change=dict(roles={ARC:["墨腹与飞白"]},cues={"A2":dict(frames=[9,12])})
        with self.assertRaises(gate.Stop):self.solo("pass",event=dict(adjust=change))
        self.assertEqual(self.solo("retry",event=dict(adjust=change))["current_system"],ARC)
        layout=gate.load(self.work)["plan"]["layout"]
        self.assertEqual(layout[ARC]["roles"],["墨腹与飞白"])
        self.assertEqual(layout[ARC]["cues"]["A2"]["frames"],[9,12])
        self.assertEqual(layout[RING]["cues"]["P"]["frames"],[12,15])
        self.assertEqual(self.review_all(),[ARC,RING])
        self.send(auto_solo=False)
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_requires_current_independent_continuous_readback(self):
        for change in (dict(batch="previous"),dict(ticket="previous"),dict(target="other"),
                       dict(isolated=False),dict(playback="scrub"),dict(playback="static"),
                       dict(systems={RING:compiled_ns()}),dict(systems={ARC:compiled_ns(),RING:compiled_ns()})):
            with self.subTest(change=change):
                self.fresh_run()
                self.begin_solo()
                with self.assertRaises(gate.Stop):self.solo(proof=change)
                with self.assertRaises(gate.Stop):self.send(auto_solo=False)

    def test_solo_needs_observation_decision_and_media(self):
        self.begin_solo()
        e,_=solo_fixture(self.work,gate.load(self.work))
        for change in (dict(observed=" "),dict(decision=" "),dict(result="maybe"),
                       dict(views=[]),dict(views=e["views"][:1]),dict(proof="missing.json")):
            with self.subTest(change=change),self.assertRaises((gate.Stop,OSError)):
                self.solo(event=change)
        self.assertEqual(self.solo()["current_system"],RING)

    def test_solo_rejects_renamed_reordered_copy_of_entire_preview(self):
        self.begin_solo()
        first,_=solo_fixture(self.work,gate.load(self.work))
        self.solo()
        copies=[]
        for idx,name in enumerate(reversed(first["views"])):
            dst=self.work/("copy%d.png"%idx)
            dst.write_bytes((self.work/name).read_bytes())
            copies.append(dst.name)
        with self.assertRaises(gate.Stop):self.solo(event=dict(views=copies))
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)

    def test_solo_never_substitutes_for_multisystem_composite(self):
        self.begin_solo()
        solo,_=solo_fixture(self.work,gate.load(self.work))
        self.review_all()
        def use_solo(event):
            event["views"]=solo["views"]
            for row in event["specialties"].values():row["view"]=solo["views"][0]
        with self.assertRaises(gate.Stop):self.send(edit_event=use_solo,auto_solo=False)
        self.send(auto_solo=False)
        with self.assertRaises(gate.Stop):self.send(True,edit_event=use_solo,auto_solo=False)
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_never_substitutes_for_multisystem_iteration(self):
        self.begin_solo()
        first,_=solo_fixture(self.work,gate.load(self.work))
        self.review_all()
        with self.assertRaises(gate.Stop):self.trial(auto_solo=False,preview=first["views"])
        self.assertEqual(self.trial(auto_solo=False)["phase"],"main")

    def test_solo_revisit_rejects_pre_adjustment_preview(self):
        self.begin_solo()
        solo,_=solo_fixture(self.work,gate.load(self.work))
        self.review_all()
        self.revisit([ARC])
        with self.assertRaises(gate.Stop):self.solo(event=dict(views=solo["views"]))
        self.assertEqual(self.review_all(),[ARC])

    def test_solo_deterministic_recapture_requires_independent_take(self):
        self.begin_solo()
        first,_=solo_fixture(self.work,gate.load(self.work))
        self.trial()
        gate.claim(self.work,"main","TEST-ONLY")
        newtake=dict(recapture="模拟同种子顺播，第二批采集 take-B")
        with self.assertRaises(gate.Stop):self.solo(event=dict(views=first["views"]),proof=newtake)
        names=[]
        for i,prior in enumerate(first["views"]):
            path=self.work/("deterministic-%d.png"%i)
            pattern.save_mask(path,8,8,hashlib.sha512(prior.encode()).digest())
            names.append(path.name)
        with self.assertRaises(gate.Stop):self.solo(event=dict(views=names))
        self.assertEqual(self.solo(event=dict(views=names),proof=newtake)["current_system"],RING)
        with self.assertRaises(gate.Stop):
            self.solo(event=dict(views=names),proof=dict(recapture="模拟跨系统冒用 take-C"))

    def test_solo_keeps_previous_media_intact_for_audit(self):
        self.begin_solo()
        e,_=solo_fixture(self.work,gate.load(self.work))
        self.solo()
        (self.work/e["views"][0]).write_bytes(b"changed for negative test")
        with self.assertRaises(gate.Stop):gate.load(self.work)

    def test_solo_blocks_unsafe_readback_including_retry(self):
        bad=compiled_ns()
        bad["compile"]["bHasErrors"]=True
        for change in (dict(systems={ARC:bad}),dict(bindings_ok=False),
                       dict(protected_ok=False),dict(conflict=True)):
            with self.subTest(change=change):
                self.fresh_run()
                self.begin_solo()
                with self.assertRaises(gate.Stop):self.solo("retry",proof=change)
                self.assertEqual(gate.load(self.work)["phase"],"blocked")
                with self.assertRaises(gate.Stop):gate.claim(self.work,"repair","TEST-ONLY")

    def test_solo_repair_rechecks_previously_passed_system(self):
        first=self.begin_solo()
        self.solo()
        with self.assertRaises(gate.Stop):self.solo(proof=dict(conflict=True))
        after=self.put(dict(target="TEST-ONLY",batch=first["batch"],state={"after":"read"},conflict=False))
        gate.submit(self.put(dict(step="inspect",after=after.name,target="TEST-ONLY",
                                  delta="确认测试冲突消失",repair_only="恢复原绑定")))
        new=gate.claim(self.work,"repair","TEST-ONLY")
        self.assertNotEqual(new["batch"],first["batch"])
        self.assertEqual(self.review_all(),[ARC,RING])
        with self.assertRaises(gate.Stop):self.trial(auto_solo=False)
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")

    def test_solo_static_local_still_checked_before_finish(self):
        self.begin_solo(local("Width"))
        with self.assertRaises(gate.Stop):self.send(True,auto_solo=False)
        self.assertEqual(self.review_all(),[ARC])
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_skips_material_only_task(self):
        claim=self.begin_solo(dict(asset(),systems=[],events={},no_ns="只校对材质输入"))
        self.assertIsNone(claim.get("current_system"))
        self.assertIsNone(claim.get("ticket"))
        self.assertEqual(self.review_all(),[])
        report=lambda r:r.update(state={"input":"simulated"})
        self.assertEqual(self.send(mutate=report,auto_solo=False)["phase"],"details")
        self.assertEqual(self.send(True,report,auto_solo=False)["phase"],"done")

    def test_solo_new_details_include_added_system(self):
        first=self.begin_solo()
        self.send(add=True)
        detail=gate.claim(self.work,"details","TEST-ONLY")
        self.assertNotEqual(first["batch"],detail["batch"])
        self.solo()
        self.assertEqual(self.solo()["current_system"],"/Game/NS_X")
        with self.assertRaises(gate.Stop):self.send(True,auto_solo=False)
        self.solo()
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_revisit_only_impacted_assets_then_composite(self):
        first=self.begin_solo()
        self.review_all()
        for systems,fields in (([],{}),([ARC,ARC],{}),(["/Game/Other"],{}),
                               ([ARC],dict(reason=" ")),([ARC],dict(batch="stale"))):
            with self.subTest(systems=systems,fields=fields),self.assertRaises(gate.Stop):
                self.revisit(systems,**fields)
        review=self.revisit([RING])
        self.assertEqual(review["batch"],first["batch"])
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)
        self.assertEqual(self.review_all(),[RING])
        review=self.revisit([RING,ARC])
        self.assertNotEqual(review["ticket"],first["ticket"])
        self.assertEqual(self.review_all(),[ARC,RING])
        self.assertEqual(self.send(auto_solo=False)["phase"],"details")
        with self.assertRaises(gate.Stop):self.revisit([ARC])
        self.assertEqual(self.send(True,auto_solo=False)["phase"],"done")

    def test_solo_new_trial_requires_fresh_passes(self):
        first=self.begin_solo()
        self.trial()
        new=gate.claim(self.work,"main","TEST-ONLY")
        self.assertNotEqual(first["batch"],new["batch"])
        self.assertNotEqual(first["ticket"],new["ticket"])
        with self.assertRaises(gate.Stop):self.send(auto_solo=False)
        self.assertEqual(self.review_all(),[ARC,RING])

    def test_without_optional_all_primary_are_required(self):
        self.start(dict(asset(),primary=["InkBody","InkVeins"]))
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):
            self.send(mutate=lambda r:r.update(changed=["InkBody"]))

    def test_optional_names_are_separate(self):
        for names in ("Tint",[1],[" "],["Tint","Tint"],["InkBody"]):
            with self.subTest(optional=names), self.assertRaises(gate.Stop):
                resolved(dict(asset(),optional=names))

    def test_optional_changed_and_skipped(self):
        for changed in ([],["Tint"],["Tint","Width"]):
            with self.subTest(changed=changed):
                self.fresh_run()
                self.start(dict(asset(),optional=["Tint","Width"]))
                gate.claim(self.work,"main","TEST-ONLY")
                def report(r):
                    r["changed"].extend(changed)
                    skipped={k:"现有值已符合目标" for k in ("Tint","Width") if k not in changed}
                    if skipped:
                        r["skipped"]=skipped
                self.assertEqual(self.send(mutate=report)["phase"],"details")
                self.assertEqual(self.send(True,report)["phase"],"done")

    def test_optional_proof_required_in_both_stages(self):
        for finish in (False,True):
            for fields in ({},dict(skipped={"Tint":" "}),dict(skipped={"Width":"宽度已合适"}),
                           dict(changed=["InkBody","Tint"],skipped={"Tint":"颜色已合适"}),
                           dict(changed=["Tint"],skipped={"InkBody":"沿用旧值"}),
                           dict(changed=["InkBody","Tint","NewLayer"])):
                with self.subTest(finish=finish,fields=fields):
                    self.fresh_run()
                    self.start(dict(asset(),optional=["Tint"]))
                    gate.claim(self.work,"main","TEST-ONLY")
                    if finish:
                        self.send(mutate=lambda r:r.update(skipped={"Tint":"颜色已合适"}))
                    with self.assertRaises(gate.Stop):
                        self.send(finish,lambda r:r.update(fields))

    def test_new_effect_can_add_details(self):
        self.start(sequence())
        gate.claim(self.work,"main","TEST-ONLY")
        self.send(add=True)
        gate.claim(self.work,"details","TEST-ONLY")
        self.assertEqual(self.send(True)["phase"],"done")

    def test_same_system_extra_does_not_duplicate_cues(self):
        self.start(sequence())
        gate.claim(self.work,"main","TEST-ONLY")
        self.send(add="same")
        plan=gate.load(self.work)["plan"]
        self.assertEqual(plan["additional_systems"],[])
        self.assertEqual(plan["sweep_cues"],["A1","A2"])
        gate.claim(self.work,"details","TEST-ONLY")
        result=self.send(True,lambda r:r["emitter_roles"][ARC].update({"尾痕":"E_InkWisp"}))
        self.assertEqual(result["phase"],"done")

    def test_error_inspect_repair(self):
        self.start(asset())
        with self.assertRaises(RuntimeError):
            with gate.writing(self.work,"main","TEST-ONLY"):
                raise RuntimeError("test-only exception")
        state=gate.load(self.work)
        self.assertEqual(state["phase"],"blocked")
        with self.assertRaises(gate.Stop):gate.claim(self.work,"repair","TEST-ONLY")
        check=self.put(dict(target="TEST-ONLY",batch=state["batch"],state={"test":1},conflict=False))
        gate.submit(self.put(dict(step="inspect",after=check.name,target="TEST-ONLY",delta="mock delta",repair_only="mock fix")))
        new=gate.claim(self.work,"repair","TEST-ONLY")
        self.assertNotEqual(new["batch"],state["batch"])
        self.send()
        self.assertEqual(self.send(True)["phase"],"done")

    def test_mixed_revise_adapt(self):
        e=asset()
        e.update(scope="revise",approach="mixed",sources=["reference","sketch"],adaptation="仅试验")
        self.assertTrue({"workflow/adapt","scene","reference-match","art/sketch"} <= routed_docs(e))
        resolved(e)

    def test_shot_metadata_and_timing(self):
        e=sequence()
        e.update(deliver="shot",shot=dict(camera="CamA",fps=[30,1],range=[0,2],size=[100,80]))
        p=resolved(e)
        proof=dict(camera="CamA",decoded=dict(sha256="test",fps=[30,1],size=[100,80],time_base=[1,300],pts=[0,10,20]))
        gate.full_playback(p,proof,{"test"})
        proof["decoded"]["pts"]=[0,20]
        with self.assertRaises(gate.Stop):gate.full_playback(p,proof,{"test"})

    def test_local_same_structure(self):
        e=local("InkBody",approach="reference")
        self.assertEqual(self.start(e)["phase"],"local")
        gate.claim(self.work,"local","TEST-ONLY")
        self.assertEqual(self.send(True)["phase"],"done")

    def test_local_sweep_preserves_structure(self):
        e=local("InkBody",motion=["surface","sweep"],non_arc="竖向光幕")
        self.assertEqual(self.start(e)["phase"],"local")
        gate.claim(self.work,"local","TEST-ONLY")
        self.assertEqual(self.send(True)["phase"],"done")

    def test_local_multiple_inputs_one_owner(self):
        e=local("Width","Opacity",local_owner=OWNER)
        self.assertEqual(self.start(e,owner_snapshot(2,0.6))["phase"],"local")
        gate.claim(self.work,"local","TEST-ONLY")
        result=self.send(True,lambda r:r.update(owner_snapshot(3,0.75)))
        self.assertEqual(result["phase"],"done")

    def test_local_multiple_inputs_require_owner_and_one_curve_only(self):
        e=local("Width","Opacity")
        for bad in (e,dict(e,local_owner=" "),dict(e,local_owner=[OWNER]),
                    dict(e,local_owner=OWNER,motion=["curve"])):
            with self.subTest(plan=bad), self.assertRaises(gate.Stop):
                resolved(bad)

    def test_local_multiple_inputs_require_baseline(self):
        baseline=owner_snapshot(2,0.6)
        for bad in (dict(inputs=baseline["inputs"]),dict(baseline,local_owner=RING),
                    dict(local_owner=OWNER),dict(baseline,inputs={}),dict(baseline,inputs=["Width","Opacity"]),
                    dict(baseline,inputs={"Width":2}),dict(baseline,inputs={"Width":2,"Opacity":None})):
            with self.subTest(baseline=bad), self.assertRaises(gate.Stop):
                self.start(local("Width","Opacity",local_owner=OWNER),bad)
            self.assertFalse(list(self.work.glob(".gate-*")))

    def test_local_multiple_inputs_must_match_actual_delta(self):
        changes={
            "missing owner":lambda r:r.pop("local_owner"),
            "wrong owner":lambda r:r.update(local_owner=RING),
            "missing inputs":lambda r:r.pop("inputs"),
            "empty inputs":lambda r:r.update(inputs={}),
            "missing target":lambda r:r["inputs"].pop("Opacity"),
            "no actual value":lambda r:r["inputs"].update(Opacity=None),
            "unchanged target":lambda r:r["inputs"].update(Width=2),
            "unlisted change":lambda r:r["inputs"].update(Tint=[0,0,1]),
            "removed input":lambda r:r["inputs"].pop("Tint"),
            "added input":lambda r:r["inputs"].update(Glow=1),
            "structure changed":lambda r:r.update(structure_unchanged=False),
        }
        for label,mutate in changes.items():
            with self.subTest(case=label):
                self.fresh_run()
                self.start(local("Width","Opacity",local_owner=OWNER),owner_snapshot(2,0.6))
                gate.claim(self.work,"local","TEST-ONLY")
                def report(r):
                    r.update(owner_snapshot(3,0.75))
                    mutate(r)
                with self.assertRaises(gate.Stop):self.send(True,report)

    def start_curve(self):
        self.start(local("InkWidth",motion=["curve"]),dict(curve=segment(0)))
        gate.claim(self.work,"local","TEST-ONLY")

    def finish_curve(self,curve,**fields):
        check=dict(curve,finding="笔宽匀速增加",comparison="比较两处无键取样的笔宽",**fields)
        return self.send(True,lambda r:r.update(curve=curve),
                         edit_event=lambda e:e["checks"].update(curve=check))

    def test_local_curve_whole_shift(self):
        self.start_curve()
        self.assertEqual(self.finish_curve(segment(20),shift=20)["phase"],"done")

    def test_local_curve_shift_preserves_shape_and_phase(self):
        shifted=segment(20)
        for fields in ({},dict(shift="20"),dict(shift=True),dict(shift=19)):
            with self.subTest(declaration=fields):
                self.fresh_run()
                self.start_curve()
                with self.assertRaises(gate.Stop):self.finish_curve(shifted,**fields)
        for edit in (dict(keys=[[20,0],[30,10],[36,15]]),dict(keys=[[20,0],[30,10],[35,14]]),
                     dict(interpolation="Linear"),dict(tangents=dict(shifted["tangents"],leave=2)),
                     dict(inside=[[22,2],[28,8]]),dict(inside=[[22,2],[27,8]])):
            with self.subTest(edit=edit):
                self.fresh_run()
                self.start_curve()
                with self.assertRaises(gate.Stop):
                    self.finish_curve(dict(shifted,**edit),shift=20)

    def test_local_curve_same_times_still_supported(self):
        self.start_curve()
        with self.assertRaises(gate.Stop):self.finish_curve(segment(0))
        self.fresh_run()
        self.start_curve()
        changed=dict(segment(0),keys=[[0,0],[10,20],[15,30]],inside=[[2,4],[7,14]],
                     tangents=dict(leave=2,arrive=2,unit="cm/frame"))
        self.assertEqual(self.finish_curve(changed)["phase"],"done")

    def begin_trial(self):
        e=sequence()
        e["explore"]=dict(scope="only InkBody, self-designed layers and A2",
             layers=True,roles=[ARC],cues=["A2"],actions=True,within=["InkBody"],
             keep_layers=["墨弧/笔腹"])
        self.start(e)
        return gate.claim(self.work,"main","TEST-ONLY")["batch"]

    def trial(self,adjust=None,mutate=None,read=None,auto_solo=True,preview=None):
        state=gate.load(self.work)
        if auto_solo:self.review_all(state)
        r=readback(state["plan"],state["batch"],state["task"]=="details")
        r["conflict"]=False
        if mutate:mutate(r)
        views=[]
        for i in range(2):
            path=self.work/("iteration%02d-%d.png"%(self.idx,i))
            pattern.save_mask(path,8,8,bytes([i*120+10])*64)
            views.append(path.name)
        e=dict(step="iterate",target="TEST-ONLY",proof=self.put(r).name,views=preview or views,
               reason="复查墨腹与交点",observed="细弧遮住卷头，第二处可晚两帧")
        if adjust is not None:e["adjust"]=adjust
        if read is not None:e["read"]=read
        return gate.submit(self.put(e))

    def test_trial_merge_drop_and_retime_then_finish(self):
        old=self.begin_trial()
        before=gate.load(self.work)["plan"]
        layers=dict(before["visual_layers"])
        del layers["墨弧/飞白"]
        patch=dict(visual_layers=layers,roles={ARC:["墨腹与背潮"]},
            add_optional=["InkBody::细丝"],cues={"A2":dict(frames=[10,13])})
        t=self.trial(patch)
        self.assertIsNone(t["batch"])
        self.assertEqual(t["phase"],"main")
        plan=gate.load(self.work)["plan"]
        self.assertEqual(set(plan["visual_layers"]),set(layers))
        self.assertEqual(plan["layout"][ARC]["roles"],["墨腹与背潮"])
        self.assertEqual(plan["layout"][ARC]["cues"]["A1"],before["layout"][ARC]["cues"]["A1"])
        self.assertEqual(plan["layout"][ARC]["cues"]["A2"]["frames"],[10,13])
        self.assertEqual(plan["sweep_cues"],["A1","A2"])
        with self.assertRaises(gate.Stop):self.send()
        self.assertNotEqual(old,gate.claim(self.work,"main","TEST-ONLY")["batch"])
        skip=lambda r:r.update(skipped={"InkBody::细丝":"主纹已经清楚，撤下细丝"})
        self.assertEqual(self.send(mutate=skip)["phase"],"details")
        self.assertEqual(self.send(True,skip)["phase"],"done")
        with self.assertRaises(gate.Stop):self.trial()

    def test_trial_immutable_inputs(self):
        old=self.begin_trial()
        for patch in ({"primary":["All"]},{"scope":"local"},{"geometry":{}},{"target":"wrong"},
                      {"roles":{RING:["other"]}},{"roles":{ARC:[]}},
                      {"cues":{"A1":{"frames":[4,9]}}},{"cues":{"A2":{"frames":[9,7]}}},
                      {"cues":{"A2":{"system":RING}}},
                      {"add_optional":["Other::new"]},{"add_optional":["InkBody::../Scene"]},
                      {"add_motion":["model"]},{"specialties":{"fx-breakup":"not detach"}},
                      {"single_layer_reason":"不应丢掉锁定的笔腹"},
                      {"visual_layers":{"墨弧/笔腹":"改变锁定要求","背潮":"沿弧"}}):
            with self.subTest(patch=patch),self.assertRaises(gate.Stop):self.trial(patch)
            self.assertEqual(gate.load(self.work)["batch"],old)
        self.assertEqual(self.trial()["phase"],"main")

    def test_trial_new_action_requests_only_missing_docs(self):
        self.begin_trial()
        patch=dict(add_motion=["detach"],specialties={"fx-breakup":"墨点离开尾端"})
        with self.assertRaisesRegex(gate.Stop,"fx-breakup"):self.trial(patch)
        self.assertEqual(self.trial(patch,read=["fx-breakup"])["phase"],"main")
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.send()
        source=lambda e:e.update(origin_source="第10帧尾缘出生，取世界空间位置")
        self.send(edit_event=source)
        self.assertEqual(self.send(True,edit_event=source)["phase"],"done")

    def test_trial_requires_matching_batch(self):
        old=self.begin_trial()
        with self.assertRaises(gate.Stop):
            self.trial(mutate=lambda r:r.update(batch="mismatch"))
        self.assertEqual(gate.load(self.work)["batch"],old)
        self.trial()
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.trial(mutate=lambda r:r.update(batch=old))

    def test_trial_blocks_faults(self):
        for change in (dict(protected_ok=False),dict(bindings_ok=False),dict(conflict=True),
                       dict(changed=["Scene"]),dict(systems={}),dict(unexpected_changes=["background"])):
            self.fresh_run()
            self.begin_trial()
            with self.subTest(change=change),self.assertRaises(gate.Stop):
                self.trial(mutate=lambda r:r.update(change))
            self.assertEqual(gate.load(self.work)["phase"],"blocked")
            with self.assertRaises(gate.Stop):self.trial()
            with self.assertRaises(gate.Stop):gate.claim(self.work,"main","TEST-ONLY")

    def test_trial_return_to_main_after_composite(self):
        for add in [False,"same",True]:
            self.fresh_run()
            self.begin_trial()
            self.send(add=add)
            if add:gate.claim(self.work,"details","TEST-ONLY")
            self.assertEqual(self.trial()["phase"],"main")
            with self.assertRaises(gate.Stop):self.send(True)
            gate.claim(self.work,"main","TEST-ONLY")
            self.send()
            self.assertEqual(self.send(True)["phase"],"done")

    def test_protected_trial_scope(self):
        for mode in ("standard","reference"):
            with self.assertRaises(gate.Stop):resolved(dict(asset(),approach=mode,explore=dict(scope="unsafe")))
        with self.assertRaises(gate.Stop):resolved(local("Opacity",explore=dict(scope="unsafe")))
        self.start(sequence())
        gate.claim(self.work,"main","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.trial(dict(cues={"A2":{"frames":[10,13]}}))
        self.assertEqual(self.trial()["phase"],"main")

    def test_local_trial_minimal_and_no_scope_change(self):
        e=local("Width")
        del e["specialties"]
        self.assertEqual(self.start(e)["phase"],"local")
        gate.claim(self.work,"local","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.trial({"roles":{ARC:["wrong"]}})
        self.assertEqual(self.trial()["phase"],"local")
        gate.claim(self.work,"local","TEST-ONLY")
        self.assertEqual(self.send(True)["phase"],"done")
        with self.assertRaises(gate.Stop):resolved(local("Width",motion=["curve"],specialties={}))
        with self.assertRaises(gate.Stop):resolved(dict(asset(),specialties={}))

    def test_layer_groups_need_full_coverage(self):
        p=resolved(sequence())
        for done in (False,True):
            r=readback(p,"batch",done)
            names=list(p["visual_layers"])
            g=dict(layers=names[:2],shared="同 MI 的输入，无法单独断开",result="背潮和墨腹一起露出")
            r["layer_review"]={names[2]:"独立隔离飞白"}
            r["layer_groups"]=[g]
            gate.check_production(p,r,[ARC,RING],done)
            for bad in (dict(shared=""),dict(result=""),dict(layers=names),dict(layers=names[:1]),
                        dict(layers=["x","y"])):
                with self.assertRaises(gate.Stop):
                    gate.check_production(p,dict(r,layer_groups=[dict(g,**bad)]),[ARC,RING],done)

    def test_reference_reading_is_conditional(self):
        quick=gate.plan_for(local("Opacity",specialties={}),True)
        seq=gate.plan_for(sequence(),True)
        for route in (quick,seq):
            self.assertFalse(set(route["required"])&set(route["recommended"]))
            self.assertTrue({"fx-boundary","workflow-gate","ue-compatibility"}<=set(route["required"]))
        self.assertTrue({"ns-layout","arc-sweep","shot-review"}<=set(seq["required"]))
        self.assertFalse({"ns-layout","shot-review","motion-curves"}&set(quick["required"]))

    def test_trial_first_system_after_material(self):
        e=asset()
        e.update(systems=[],events={},no_ns="材质预览")
        self.start(e)
        gate.claim(self.work,"main","TEST-ONLY")
        def add_system(ev):
            ev.update(extras=["Pulse"],additional_systems=[RING],read=["workflow/emitter-review"],
                      extra_plan={"Pulse":dict(gap="接点不清楚",driver="独立粒子",exit="收缩")},
                      extra_events={"脉冲":dict(system=RING,roles=["收缩"])})
        self.send(mutate=lambda r:r.update(state={"input":"real"}),edit_event=add_system)
        gate.claim(self.work,"details","TEST-ONLY")
        self.assertEqual(self.trial()["phase"],"main")
        self.assertEqual(gate.load(self.work)["plan"]["systems"],[RING])
        gate.claim(self.work,"main","TEST-ONLY")
        self.send()
        self.assertEqual(self.send(True)["phase"],"done")

    def test_report_post_main_fault_and_revalidate(self):
        self.begin_trial()
        self.send()
        state=gate.load(self.work)
        gate.submit(self.put(dict(step="error",target="TEST-ONLY",symptom="重开后看不到主纹")))
        self.assertEqual(gate.load(self.work)["phase"],"blocked")
        after=self.put(dict(target="TEST-ONLY",batch=state["batch"],state={"after":"read"},conflict=False))
        gate.submit(self.put(dict(step="inspect",after=after.name,target="TEST-ONLY",delta="复测",repair_only="恢复主纹")))
        gate.claim(self.work,"repair","TEST-ONLY")
        with self.assertRaises(gate.Stop):self.trial()
        self.send()
        self.assertEqual(self.send(True)["phase"],"done")

    def test_return_to_trial_rejects_known_faults(self):
        for fault in (lambda r:r.update(sweep_check={"A1":{"passes":1,"wrap":True}}),
                      lambda r:r["shot_bindings"][ARC][0].update(frames=[3,7]),
                      lambda r:r.update(stage_unchanged=False)):
            self.fresh_run()
            self.begin_trial()
            self.send()
            with self.assertRaises(gate.Stop):self.trial(mutate=fault)
            self.assertEqual(gate.load(self.work)["phase"],"blocked")

    def test_final_failed_replay_cannot_become_trial(self):
        self.begin_trial()
        self.send()
        with self.assertRaises(gate.Stop):
            self.send(True,lambda r:r["sweep_check"]["A1"].update(wrap=True))
        self.assertEqual(gate.load(self.work)["phase"],"blocked")
        with self.assertRaises(gate.Stop):self.trial()

    def test_requires_current_docs(self):
        e=sequence()
        e["read"]=gate.plan_for(e,True)["required"]
        e["read"].remove("fx-boundary")
        with self.assertRaisesRegex(gate.Stop,"fx-boundary"):gate.plan_for(e)

    def test_mask_signal_and_safe_output(self):
        for style in ("ink","feather","cloud"):
            out=self.work/style
            a=pattern.generate(style,17,256,out)
            b=pattern.generate(style,17,256,self.work/(style+"repeat"))
            self.assertEqual(a,b)
            self.assertNotEqual(a["sha256"],pattern.generate(style,23,256,self.work/(style+"new"))["sha256"])
            self.assertEqual(len(set(a["sha256"].values())),4)
            for name,sha in a["sha256"].items():
                self.assertEqual(sha,hashlib.sha256((out/name).read_bytes()).hexdigest())
                w,h,raw,mode=png.read_png(str(out/name))
                self.assertEqual((w,h,mode),(256,64,0))
                vals=raw[0::4]
                self.assertGreater(len(set(vals)),15)
                self.assertFalse(any(vals[:w]+vals[-w:]+vals[::w]+vals[w-1::w]))
            with self.assertRaises(FileExistsError):pattern.generate(style,17,256,out)
        with self.assertRaises(ValueError):pattern.generate("ink",17,256,self.work/"Content"/"new")
        with self.assertRaises(ValueError):pattern.generate("ink",17,0,self.work/"bad")


if __name__=="__main__":
    unittest.main()
