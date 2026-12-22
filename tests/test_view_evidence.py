"""Offline synthetic records only. Run python -B tests/test_view_evidence.py -v."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

fixture=runpy.run_path(str(Path(__file__).with_name("test_astra.py")))
gate=fixture["gate"]


class ViewEvidence(unittest.TestCase):
    def setUp(self):
        self.case=fixture["Cases"]()
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.root=self.case.work
        self.case.begin_solo()

    def capture(self,emitter=None,tag="test",same=True):
        state=gate.load(self.root)
        ticket=state["ticket"]
        space=fixture["space_fixture"](self.root,tag+ticket,"sequential")
        log=dict(ticket=ticket,system=state["current_system"],emitter=emitter,
                 at=space["at"],explanation="模拟对镜面片在纯色背景中朝向各视口",captures={})
        # Three independent, deterministic PNG writes with the same synthetic pixels.
        for axis,xyz in (("front",[1,0,0]),("top",[0,0,1]),("side",[0,-1,0])):
            file=space["files"][axis]
            if same or axis!="side":
                file=space["files"][axis]="new-"+file
                fixture["pattern"].save_mask(self.root/file,8,8,bytes(range(64)))
            p=self.root/file
            log["captures"][axis]=dict(id=tag+"-"+axis,file=file,sha256=gate.fingerprint(p),
                 trigger="synthetic-1",time_s=0.18,projection="perspective",
                 offset_cm=[500*n for n in xyz],forward=[-n for n in xyz])
        return space,log

    def attach(self,space,log):
        return dict(space,capture_log=self.case.put(log).name)

    def test_system_all_equal_log_is_pinned(self):
        space,log=self.capture()
        space=self.attach(space,log)
        self.case.solo(event=dict(space=space))
        self.assertEqual(len(gate.load(self.root)["solo"]["view_capture_ids"]),3)
        (self.root/space["capture_log"]).write_text("{}",encoding="utf8")
        with self.assertRaises(gate.Stop):gate.load(self.root)

    def test_sprite_emitter_two_equal_views(self):
        state=gate.load(self.root)
        _,proof=fixture["solo_fixture"](self.root,state)
        emitter="E_飞白"
        space,log=self.capture(emitter,same=False)
        take=proof["emitter_review"][emitter]
        for row in log["captures"].values():row["projection"]="orthographic"
        take["space"]=self.attach(space,dict(log,emitter=None))
        with self.assertRaises(gate.Stop):self.case.solo(proof=proof)
        take["space"]=self.attach(space,log)
        self.assertEqual(self.case.solo(proof=proof)["current_system"],fixture["RING"])

    def test_duplicate_or_inconsistent_evidence(self):
        space,log=self.capture()
        with self.assertRaises(gate.Stop):self.case.solo(event=dict(space=space))
        for field,value in (("id","test-front"),("trigger","different"),("time_s",0.19),
                            ("projection","orthographic"),("projection","invalid"),
                            ("offset_cm",[500,0,0]),("forward",[0,0,1]),("forward",[0,1,0]),
                            ("file","renamed.png"),("sha256","0"*64)):
            bad=deepcopy(log)
            bad["captures"]["top"][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(gate.Stop):
                self.case.solo(event=dict(space=self.attach(space,bad)))
        for key in ("ticket","system","at","explanation"):
            with self.subTest(key=key),self.assertRaises(gate.Stop):
                self.case.solo(event=dict(space=self.attach(space,dict(log,**{key:""}))))

    def test_alias_is_not_a_new_capture(self):
        space,log=self.capture()
        alias=self.root/"alias.png"
        try:alias.hardlink_to(self.root/space["files"]["front"])
        except (NotImplementedError,OSError) as exc:self.skipTest(str(exc))
        space["files"]["top"]=log["captures"]["top"]["file"]=alias.name
        with self.assertRaises(gate.Stop):
            self.case.solo(event=dict(space=self.attach(space,log)))

    def test_spatial_log_does_not_replace_time_samples(self):
        space,log=self.capture()
        event,_=fixture["solo_fixture"](self.root,gate.load(self.root))
        time=event["views"][0]
        for views in ([time],[time,time]):
            with self.assertRaises(gate.Stop):
                self.case.solo(event=dict(space=self.attach(space,log),views=views))
        renamed=self.root/"renamed-main.png"
        renamed.write_bytes((self.root/time).read_bytes())
        space["files"]["side"]=renamed.name
        log["captures"]["side"].update(file=renamed.name,sha256=gate.fingerprint(renamed))
        with self.assertRaises(gate.Stop):
            self.case.solo(event=dict(space=self.attach(space,log)))

    def test_cross_system_and_reused_ids(self):
        space,log=self.capture()
        self.case.solo(event=dict(space=self.attach(space,log)))
        other,repeat=self.capture(same=False)
        with self.assertRaisesRegex(gate.Stop,"ID"):
            self.case.solo(event=dict(space=self.attach(other,repeat)))
        other,repeat=self.capture(tag="independent")
        with self.assertRaisesRegex(gate.Stop,"整组重复"):
            self.case.solo(event=dict(space=self.attach(other,repeat)))

if __name__=="__main__":
    unittest.main()
