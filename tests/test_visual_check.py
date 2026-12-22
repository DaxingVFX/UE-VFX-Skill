"""Synthetic media and offline stage transitions. No engine, scene, or actual approval."""
from pathlib import Path
import runpy
import unittest


base=runpy.run_path(str(Path(__file__).with_name("test_astra.py")))
g=base["gate"]


def air():
    p=dict(base["asset"](),motion=["other"],approach="reference",
           specialties={"element-air":"沿窗口散开的边缘","fx-impact":"近景脉冲"})
    return p


class Traces(unittest.TestCase):
    def setUp(self):
        self.p=base["resolved"](air())
        self.files={"a.png":"one","copy.png":"one","b.png":"two","other.png":"three","take.mov":"film"}
        self.ev=dict(step="main",views=["a.png","copy.png","b.png","take.mov"],specialties={
            k:dict(control="云团相位",at="预览 4–8",result="离开窗边，露出窗棂",view="a.png",
                   trace=[[4,"a.png","窗角被遮住"],[8,"b.png","边缘散开"]]) for k in self.p["specialties"]})

    def check(self):
        g.check_specialties(self.p,self.ev,self.files,{"film"})

    def test_route_and_read_hashes(self):
        for p in (air(),base["local"]("Rise",motion=["other"]),dict(air(),systems=[],events={},no_ns="独立 MI")):
            route=g.plan_for(p,True)
            self.assertFalse(route["write_permit"])
            self.assertIn(route["visual_check"]["guide"],route["required"])
            self.assertIn(route["visual_check"]["records"],base["resolved"](p)["hashes"])
        self.assertNotIn("visual_check",g.plan_for(base["local"]("Tone",specialties={}),True))

    def test_air_claim_with_one_still_does_not_establish_motion(self):
        row=self.ev["specialties"]["element-air"]
        row.pop("trace")
        with self.assertRaisesRegex(g.Stop,"element-air"):self.check()
        row["trace"]=[[4,"a.png","有一小团雾"]]
        with self.assertRaises(g.Stop):self.check()

    def test_reject_bad_time_duplicate_still_or_unrelated_view(self):
        row=self.ev["specialties"]["element-air"]
        first,last=row["trace"]
        for other in ([4,"b.png","有烟"],[1,"b.png","后退"],[True,"b.png","退"],
                      [8,"a.png","退"],[8,"copy.png","退"],[9,"other.png","退"],
                      [8,"b.png",first[2]],[9,"b.png",""],[10,"b.png"]):
            row["trace"]=[first,other]
            with self.subTest(other=other),self.assertRaises(g.Stop):self.check()
        row["trace"]=[first,last]
        row["view"]="copy.png"
        with self.assertRaises(g.Stop):self.check()
        row["view"]="a.png"
        self.check()

    def test_cross_specialty_frame_alias_and_repeated_empty_background(self):
        row=self.ev["specialties"]["fx-impact"]
        row["trace"][0][0]=2
        with self.assertRaisesRegex(g.Stop,"两个帧号"):self.check()
        row["trace"][0][0]=4
        row["trace"].append([10,"copy.png","暗底复原"])
        with self.assertRaisesRegex(g.Stop,"repeat"):self.check()
        row["repeat"]="左右空场分别采集，闪光亮起前后恰好一致"
        self.check()

    def test_visible_single_frame_flash_can_remain_sharp(self):
        self.ev["specialties"]["fx-impact"].update(view="take.mov",
            trace=[[1,"take.mov","亮点还没出现"],[2,"take.mov","接触点瞬亮"],[3,"take.mov","回到暗底"]])
        self.check()

    def test_final_shot_trace_and_original_range(self):
        self.ev["step"]="finish"
        self.p["shot"]={"range":[-2,4]}
        for row in self.ev["specialties"].values():
            row.update(view="take.mov",frames=[-1,3],trace=[[-1,"take.mov","首次露出"],[3,"take.mov","末梢退出"]])
        def validate():
            self.check()
            g.check_shot_cues(self.p,self.ev,{"decoded":{"sha256":"film"}},self.files)
        validate()
        row=self.ev["specialties"]["element-air"]
        row["frames"]=[-1,4]
        with self.assertRaises(g.Stop):validate()
        row["trace"][1][0]=5
        row["frames"]=[-1,5]
        with self.assertRaises(g.Stop):validate()
        row["trace"][1]=[4,"b.png","判断用预览代替成片"]
        row["frames"]=[-1,4]
        with self.assertRaises(g.Stop):validate()

    def test_single_frame_delivery_distinct_from_full_length_approval(self):
        self.ev["step"]="finish"
        self.p["shot"]={"range":[22,22]}
        for row in self.ev["specialties"].values():
            row.update(view="take.mov",frames=[22],trace=[[22,"take.mov","仅见闪光峰值"]])
        self.check()
        self.p["shot"]["range"]=[22,23]
        with self.assertRaises(g.Stop):self.check()

    def test_unresolved_first_read_cannot_be_approved(self):
        look=dict(mode="independent",source="本地评审",saw="只读到白光",delta="雾被遮住",
                  focus="element-air",frame=4,verdict="keep")
        for change in [dict(verdict=v) for v in ("missing","weak","wrong","unknown")]+[
                dict(source=""),dict(mode="auto"),dict(focus="not-a-specialty"),dict(frame=5),
                dict(frame=True),dict(saw=look["delta"])]:
            with self.subTest(change=change),self.assertRaises(g.Stop):
                g.check_look(self.p,dict(self.ev,look=dict(look,**change)))


class VisualStages(unittest.TestCase):
    def setUp(self):
        self.run=base["Cases"]()
        self.run.setUp()
        self.addCleanup(self.run.doCleanups)

    def test_missing_emitter_trace_blocks_solo(self):
        r=self.run
        r.begin_solo(air())
        _,proof=base["solo_fixture"](r.work,g.load(r.work))
        take=next(iter(proof["emitter_review"].values()))
        take.pop("trace")
        with self.assertRaisesRegex(g.Stop,"trace"):r.solo(proof=proof)
        self.assertEqual(r.solo()["visual_check"]["stage"],"main")

    def test_technical_pass_alone_and_unresolved_visual_deficit(self):
        r=self.run
        r.begin_solo(air())
        r.review_all()
        with self.assertRaisesRegex(g.Stop,"look"):r.send(edit_event=lambda e:e.pop("look"))
        self.assertEqual(r.send()["visual_check"]["stage"],"finish")
        with self.assertRaisesRegex(g.Stop,"element-air"):
            r.send(True,edit_event=lambda e:e["specialties"]["element-air"].pop("trace"))
        with self.assertRaisesRegex(g.Stop,"视觉"):
            r.send(True,edit_event=lambda e:e["look"].update(verdict="weak"))
        self.assertEqual(g.load(r.work)["phase"],"blocked")
        with self.assertRaises(g.Stop):r.send(True)

    def test_retry_requires_comparable_pair_and_survives_missing_evidence(self):
        r=self.run
        r.begin_solo(air())
        retry=r.solo("retry")
        pending=r.solo("unverified")
        self.assertEqual(retry["compare_to"],pending["compare_to"])
        e,_=base["solo_fixture"](r.work,g.load(r.work))
        reference=e["compare"]
        for mod in (None,dict(variable=""),dict(prediction=""),dict(tradeoff=""),
                    dict(before=[5,"not-the-trial.png","Cam"]),dict(after=[7,e["views"][0],"Cam"]),
                    dict(after=[5,e["views"][0],"CamB"]),dict(after=[5,"missing.png","Cam"])):
            trial=dict(reference,**mod) if mod else None
            with self.subTest(mod=mod),self.assertRaises(g.Stop):r.solo(event=dict(compare=trial))
        self.assertEqual(r.solo()["remaining"],0)

    def test_iterate_requires_comparison_then_reopen(self):
        r=self.run
        r.begin_solo(air())
        r.trial()
        g.claim(r.work,"main","TEST-ONLY")
        status=r.solo()["visual_check"]
        self.assertEqual(status["compare_to"],g.load(r.work)["plan"]["prior_trial"])
        with self.assertRaisesRegex(g.Stop,"compare"):r.send(edit_event=lambda e:e.pop("compare"))
        self.assertEqual(r.send()["phase"],"details")
        with self.assertRaises(g.Stop):r.send(True,lambda p:p.update(reopened=False))
        self.assertEqual(r.send(True)["phase"],"done")

    def test_rechecked_needs_isolation_evidence_and_pins_it(self):
        r=self.run
        r.begin_solo(air())
        r.review_all()
        def decision(e):
            e["look"]["verdict"]="rechecked"
        with self.assertRaisesRegex(g.Stop,"compare"):r.send(edit_event=decision)
        path=r.work/"isolated.png"
        base["pattern"].save_mask(path,8,8,bytes([73])*64)
        def confirmed(e):
            decision(e)
            e["compare"]=base["comparison"]([path.name],e["views"])
        self.assertEqual(r.send(edit_event=confirmed)["phase"],"details")
        path.write_bytes(b"new input")
        with self.assertRaises(g.Stop):g.load(r.work)

    def test_force_real_files_and_current_trace_in_comparison(self):
        r=self.run
        names=["test0.png","test1.png"]
        for i,name in enumerate(names):
            base["pattern"].save_mask(r.work/name,8,8,bytes([20+i])*64)
        evidence={}
        g.visual(r.work,{"views":names},evidence,True)
        with self.assertRaisesRegex(g.Stop,"同一文件"):
            g.visual(r.work,{"views":names+["./test0.png"]},evidence,True)
        test=base["comparison"](["./test0.png"],names)
        event=dict(step="finish",views=names,compare=test,
                   specialties={"fx-impact":{"trace":base["trace"](names)}})
        test["unchanged"]="second recording"
        with self.assertRaisesRegex(g.Stop,"别名"):
            g.check_comparison(r.work,event,evidence)
        path=r.work/"prior.png"
        path.write_bytes((r.work/names[0]).read_bytes())
        test["before"][1]=path.name
        test["before"][0]=test["after"][0]=999
        with self.assertRaisesRegex(g.Stop,"trace"):
            g.check_comparison(r.work,event,evidence,plan=air())
        test["before"][0]=test["after"][0]=5
        g.check_comparison(r.work,event,evidence,plan=air())
        del test["unchanged"]
        with self.assertRaisesRegex(g.Stop,"独立采集"):
            g.check_comparison(r.work,event,evidence,plan=air())

    def test_pending_pair_survives_repair(self):
        r=self.run
        first=r.begin_solo(air())
        retry=r.solo("retry")
        g.submit(r.put(dict(step="error",target="TEST-ONLY",symptom="模拟接口失败")))
        after=r.put(dict(target="TEST-ONLY",batch=first["batch"],state={"after":"read"},conflict=False))
        g.submit(r.put(dict(step="inspect",after=after.name,target="TEST-ONLY",
                            delta="核实已写范围",repair_only="修正绑定")))
        repaired=g.claim(r.work,"repair","TEST-ONLY")
        self.assertEqual(repaired["compare_to"],retry["compare_to"])
        with self.assertRaises(g.Stop):r.solo(event={"compare":None})
        self.assertEqual(r.solo()["remaining"],0)

    def test_one_frame_local_shot_demands_motion_context(self):
        r=self.run
        p=base["local"]("Tint",systems=[],no_ns="独立单帧校色",motion=["other"],
                        sequence="/Fake/Test",stage="fixed",deliver="shot",
                        shot=dict(camera="Cam",fps=[24,1],range=[7,7],size=[16,16]))
        r.begin_solo(p)
        # Minimal synthetic signature only. No claim of decoding an actual movie.
        path=r.work/"test.mov"
        path.write_bytes(b"0000ftypqt  "+bytes(72))
        def proof(raw):
            raw.update(state={"Tint":4},camera="Cam",decoded=dict(sha256=g.fingerprint(path),
                       size=[16,16],fps=[24,1],time_base=[1,24],pts=[0]))
        def edit(e,extra=False):
            e.update(views=[path.name]+(e["views"] if extra else []),playback="test, F7")
            e["look"]["frame"]=7
            for row in e["specialties"].values():
                row.update(frames=[7],trace=[[7,path.name,"闪光峰值"]],view=path.name)
        with self.assertRaisesRegex(g.Stop,"独立动态预览"):
            r.send(True,proof,edit_event=edit)
        self.assertEqual(r.send(True,proof,edit_event=lambda e:edit(e,True))["phase"],"done")

    def test_static_local_preserves_minimal_path(self):
        r=self.run
        r.begin_solo(base["local"]("Tint",specialties={}))
        self.assertNotIn("visual_check",r.solo())
        self.assertEqual(r.send(True)["phase"],"done")


if __name__=="__main__":
    unittest.main()
