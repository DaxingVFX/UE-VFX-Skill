"""Offline 14.1 tests. No Unreal writes or assertions about aesthetic merit."""
from pathlib import Path
import runpy
import shutil
import unittest

base=runpy.run_path(str(Path(__file__).with_name("test_astra.py")))
gate=base["gate"]
arc=base["ARC"]

class Choice(unittest.TestCase):
    def test_source_specific_criteria_and_locks(self):
        for method in ("creative","reference","sketch","named","standard","mixed"):
            e=dict(base["sequence"](),approach=method,optional=["OnlyHere"])
            if method=="mixed":e["sources"]=["sketch","reference"]
            route=gate.plan_for(e,True)
            self.assertFalse(route["write_permit"])
            c=route["trial"]["choice"]
            self.assertIn(c["guide"],route["required"])
            self.assertEqual(c["optional"],["OnlyHere"])
            self.assertEqual(c["sources"],e.get("sources",[method]))
            self.assertEqual(len(c["basis"]),len(c["sources"]))
            self.assertEqual(c["goal"],e["goal"])
            self.assertEqual(route["trial"]["hold"],e["keep"])
            self.assertNotIn("explore",base["resolved"](e))
            self.assertIn("review-takes",route["recommended"])
            self.assertNotIn("review-takes",route["required"])

    def test_static_and_local_remain_bounded(self):
        for e in (base["asset"](),base["local"]("Opacity")):
            r=gate.plan_for(e,True)
            self.assertNotIn("choice",r["trial"])
            self.assertNotIn("technique-choice",r["required"])
        for e in (dict(base["sequence"](),read_only=True),dict(base["sequence"](),invocation={"authorized":False})):
            with self.assertRaises(gate.Stop):gate.plan_for(e,True)

    def test_only_actionable_states_show_candidates(self):
        p=base["resolved"](base["sequence"]())
        result=[]
        for k in ("solo","retry","revisit"):
            t=gate.art_focus(p,arc,{"result":k})["trial"]["choice"]
            self.assertEqual(t["system"],arc)
            result.append(t["action"])
        self.assertEqual(len(set(result)),3)
        self.assertNotIn("trial",gate.art_focus(p,arc,{"repair":True}))
        self.assertNotIn("trial",gate.art_focus(p,arc,{"result":"unverified"}))
        original=gate.trial_advice(p,"route")["choice"]
        self.assertGreater(len(gate.trial_advice(dict(p,motion=p["motion"]+["detach"]),"route")["choice"]["discriminators"]),len(original["discriminators"]))

    def test_trial_guide_cannot_be_omitted_or_grant_structure(self):
        e=dict(base["sequence"](),approach="reference")
        docs=gate.plan_for(e,True)["required"]
        with self.assertRaisesRegex(gate.Stop,"technique-choice"):
            gate.plan_for(dict(e,read=[x for x in docs if x!="technique-choice"]))
        with self.assertRaises(gate.Stop):
            gate.plan_for(dict(e,explore=dict(scope="擅自换轨",cues=["A2"])),True)

    def test_rollback_requires_previous_loser_and_new_capture(self):
        h=base["Cases"]()
        h.setUp()
        self.addCleanup(h.doCleanups)
        h.start(dict(base["sequence"](),approach="sketch"))
        gate.claim(h.work,"main","TEST-ONLY")
        a=h.solo("retry")
        b=h.solo("retry")
        self.assertNotEqual(a["compare_to"],b["compare_to"])
        before=gate.load(h.work)
        ev,proof=base["solo_fixture"](h.work,before)
        for new,old in zip(ev["views"],a["compare_to"]):
            shutil.copyfile(h.work/old,h.work/new)
        ev["proof"]=h.put(proof).name
        with self.assertRaisesRegex(gate.Stop,"recapture"):gate.submit(h.put(ev))
        proof["recapture"]="模拟复采同样条件下已恢复笔腹，第3次"
        ev["proof"]=h.put(proof).name
        current=ev["compare"]
        ev["compare"]=base["comparison"](a["compare_to"],ev["views"])
        with self.assertRaisesRegex(gate.Stop,"上一轮"):gate.submit(h.put(ev))
        self.assertEqual(before,gate.load(h.work))
        ev["compare"]=current
        ev["compare"].update(variable="恢复原笔腹输入",prediction="回钩不再遮住交点",
            finding="原留白重现",tradeoff="少一笔侧光")
        result=gate.submit(h.put(ev))
        self.assertNotEqual(result["current_system"],arc)
        h.review_all()
        h.send()
        self.assertEqual(h.send(True)["phase"],"done")

if __name__=="__main__":unittest.main()
