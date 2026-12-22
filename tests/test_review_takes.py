"""Synchronized offline viewing must preserve pixels, omit labels, and reject bad inputs."""
import base64
import json
from io import BytesIO
from pathlib import Path
import hashlib
import sys
import tempfile
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]/"Unreal-VFX-skill"/"skills"/"unreal-vfx"/"scripts"
sys.path.insert(0,str(SCRIPTS))
try:
    import review_takes
finally:
    sys.path.pop(0)
try:
    from PIL import Image,PngImagePlugin
except ImportError:
    Image=None

@unittest.skipUnless(Image,"Optional Pillow is not installed")
class Takes(unittest.TestCase):
    def setUp(self):
        w=tempfile.TemporaryDirectory()
        self.addCleanup(w.cleanup)
        self.root=Path(w.name)
        self.out=self.root/"test"
        self.takes=[("source_label_"+str(i),self.root/("private_take_"+str(i))) for i in range(3)]
        meta=PngImagePlugin.PngInfo()
        meta.add_text("Title","SECRET_IMAGE_TITLE")
        for i,(label,p) in enumerate(self.takes):
            p.mkdir()
            for frame in range(7,11):
                Image.new("RGB",(16,12),(i*40,frame,12)).save(p/("%02d.png"%frame),pnginfo=meta)
    def build(self,**options):
        kwargs=dict(dest=self.out,takes=self.takes,span=[7,10],fps=23.976,example="00.png")
        return review_takes.build(**dict(kwargs,**options))
    def test_round_trip_anonymous_and_in_sync(self):
        before={p:p.read_bytes() for p in self.root.rglob("*.png")}
        out=self.build()
        raw=(out/"review.html").read_text("utf8")
        meta=json.loads((out/"key.json").read_text("utf8"))
        self.assertNotIn("source_label_",raw)
        self.assertNotIn("private_take_",raw)
        self.assertNotIn(str(self.root),raw)
        self.assertEqual(set(meta["key"]),{"A","B","C"})
        self.assertEqual({item["label"] for item in meta["key"].values()},set(dict(self.takes)))
        obj=json.loads(raw.split('type="application/json">',1)[1].split("</script>",1)[0])
        self.assertEqual((obj["first"],obj["last"],obj["fps"],obj["size"]),(7,10,23.976,[16,12]))
        for alias,item in meta["key"].items():
            self.assertEqual(len(obj["frames"][alias]),4)
            for i,png in enumerate(obj["frames"][alias]):
                p=dict(self.takes)[item["label"]]/("%02d.png"%(i+7))
                self.assertEqual(item["sha256"][i],hashlib.sha256(before[p]).hexdigest())
                with Image.open(BytesIO(base64.b64decode(png))) as img, Image.open(p) as original:
                    self.assertNotIn("Title",img.info)
                    self.assertEqual(img.tobytes(),original.tobytes())
        self.assertTrue(all(p.read_bytes()==b for p,b in before.items()))
    def test_gap_stops_before_output(self):
        with self.assertRaises(OSError):self.build(span=(7,11))
        self.assertFalse(self.out.exists())
    def test_no_clobbering(self):
        self.out.mkdir()
        with self.assertRaises(ValueError):self.build()
        self.assertEqual(list(self.out.iterdir()),[])
    def test_incompatible_takes(self):
        for mode,size in [("RGB",(12,16)),("RGBA",(16,12))]:
            Image.new(mode,size).save(self.takes[-1][1]/"09.png")
            with self.assertRaises(ValueError):self.build()
            self.assertFalse(self.out.exists())
    def test_mixed_up_inputs(self):
        a,b,c=self.takes
        for patch in [dict(takes=[a]),dict(takes=[a,("X",a[1])]),dict(takes=[a,(a[0],b[1])]),
                      dict(example="../00.png"),dict(span=[10,7]),dict(fps=0),dict(fps=float('nan'))]:
            with self.assertRaises(ValueError):self.build(**patch)
            self.assertFalse(self.out.exists())
    def test_negative_result_is_allowed(self):
        for f in self.takes[0][1].glob("*.png"):
            (self.takes[1][1]/f.name).write_bytes(f.read_bytes())
        out=self.build(takes=self.takes[:2])
        values=list(json.loads((out/"key.json").read_text("utf8"))["key"].values())
        self.assertEqual(values[0]["sha256"],values[1]["sha256"])

if __name__=="__main__":unittest.main()
