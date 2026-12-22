"""Behavioral tests of scoped material guidance and four-way offline image comparisons."""
from copy import deepcopy
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
base=runpy.run_path(str(HERE/"test_astra.py"))
gate=base["gate"]
sys.path.insert(0,str(HERE.parent/"Unreal-VFX-skill/skills/unreal-vfx/scripts"))
try:
    from compare_inputs import compare
finally:
    sys.path.pop(0)
try:
    from PIL import Image
except ImportError:
    Image=None

class Inside(unittest.TestCase):
    def test_routes_for_template_and_generic(self):
        for mode in ("sketch","reference","creative","standard"):
            for mat in ("guiyue","existing"):
                e=dict(base["sequence"](),approach=mode,material=mat)
                r=gate.plan_for(e,True)
                self.assertTrue({"material-study","technique-choice"}<=set(r["required"]))
                self.assertEqual(r["trial"]["inside"]["layers"],e["layer_intents"])
                self.assertEqual("guiyue" in r["required"],mat=="guiyue")
                self.assertEqual(r["trial"]["choice"]["sources"],[mode])
                self.assertFalse(r["write_permit"])
                self.assertIn("material-motion",r["recommended"])
                with self.assertRaisesRegex(gate.Stop,"material-study"):
                    gate.plan_for(dict(e,read=[k for k in r["required"] if k!="material-study"]))
    def test_visibility_of_matching_layers_only(self):
        p=base["resolved"](base["sequence"]())
        original=deepcopy(p)
        for ns in p["systems"]:
            visible={n:m for n,m in p["layer_intents"].items() if p["layer_systems"][n]==ns}
            actions=[]
            for stage in ("solo","retry","revisit"):
                x=gate.art_focus(p,ns,dict(result=stage))["trial"]["inside"]
                self.assertEqual(ns,x["system"])
                self.assertEqual(visible,x["layers"])
                self.assertEqual(set(x["tests"]),set(visible.values()))
                actions.append(x["action"])
            self.assertEqual(len(set(actions)),3)
        self.assertEqual(p,original)
    def test_no_material_static_or_local(self):
        bare=gate.plan_for(dict(base["sequence"](),material="none"),True)
        self.assertNotIn("inside",bare["trial"])
        static=gate.plan_for(base["asset"](),True)
        self.assertEqual(static["trial"]["inside"]["scope"],"still")
        self.assertNotIn("tests",static["trial"]["inside"])
        e=dict(base["local"]("Width"),material="guiyue")
        item=gate.plan_for(e,True)["trial"]["inside"]
        self.assertEqual(item["scope"],"local")
        self.assertEqual(item["inputs"],["Width"])
        self.assertNotIn("layers",item)
    def test_known_intents_without_explicit_motion(self):
        p=base["resolved"](base["sequence"]())
        p["motion"]=["other"]
        for mode in gate.LAYER_MODES:
            current=dict(p,layer_intents={"x":mode},layer_systems={"x":base["ARC"]})
            item=gate.material_focus(current,"solo",base["ARC"])
            self.assertEqual(set(item["tests"]),{mode})
            self.assertEqual(gate.needs_material_motion(current),mode not in ("steady","geometry"))
    def test_no_authority_from_advice(self):
        for e in (dict(base["sequence"](),read_only=True),dict(base["sequence"](),invocation=dict(authorized=False))):
            with self.assertRaises(gate.Stop):gate.plan_for(e,True)
        p=base["resolved"](base["sequence"]())
        for q in (dict(repair=True),dict(result="unverified")):
            self.assertNotIn("trial",gate.art_focus(p,base["ARC"],q))

@unittest.skipIf(Image is None,"Pillow optional")
class Contribution(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.folders=[]
        for k,values in enumerate(([10,10],[10,50],[20,30],[20,30])):
            folder=self.root/str(k)
            folder.mkdir()
            self.folders.append(folder)
            for i,val in enumerate(values,4):
                im=Image.new("L",(2,1),128)
                im.putpixel((0,0),val)
                im.save(folder/f"f{i:04d}.png")
    def report(self):
        return compare(*self.folders,(4,5),[("test",0,0,1,1),("protected",1,0,1,1)])
    def test_suppression_and_protection(self):
        data=self.report()
        self.assertEqual(data["peak_frames"]["test"]["A_alone"],5)
        self.assertEqual(data["frames"][1]["regions"]["test"],dict(A_alone=40,A_with_B=0,B_alone=20,B_with_A=20))
        for f in data["frames"]:self.assertEqual(set(f["regions"]["protected"].values()),{0})
        self.assertEqual(data["peak_frames"]["protected"]["A_with_B"],4)
    def test_conditional_response(self):
        self.folders[1],self.folders[3]=self.folders[3],self.folders[1]
        self.folders[0],self.folders[2]=self.folders[2],self.folders[0]
        r=self.report()["frames"][1]["regions"]["test"]
        self.assertEqual((r["A_alone"],r["A_with_B"]),(0,40))
    def test_wrong_folder_and_size(self):
        Image.new("L",(4,1),40).save(self.folders[3]/"f0005.png")
        with self.assertRaises(ValueError):self.report()
        self.folders[3]=self.folders[2]
        with self.assertRaises(ValueError):self.report()
    def test_missing_frame(self):
        with self.assertRaises(OSError):compare(*self.folders,(4,6),[("test",0,0,1,1)])

if __name__=="__main__":unittest.main()
