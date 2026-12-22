"""Offline image differences, no UE project needed."""
from pathlib import Path
import runpy
import tempfile
import unittest

try:
    from PIL import Image
except ImportError:
    Image = None

HERE = Path(__file__).resolve().parents[1]
trace = runpy.run_path(str(HERE / "Unreal-VFX-skill/skills/unreal-vfx/scripts/trace_regions.py"))["trace"]
BOXES = [("左", 0, 0, 1, 1), ("右", 1, 0, 1, 1)]


@unittest.skipIf(Image is None, "Pillow is optional")
class TraceRegions(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.other = self.root / "before"
        self.other.mkdir()
        for i, pixels in enumerate([(0, 0), (90, 0), (90, 60), (0, 0)], start=6):
            a = Image.new("L", (2, 1))
            a.putdata(pixels)
            a.save(self.root / f"f{i:04d}.png")
            Image.new("L", (2, 1), 30).save(self.other / f"{i:02d}.png")

    def read(self, **kw):
        return trace(self.root, (6, 9), BOXES, **kw)["frames"]

    def test_arrivals_then_shared_drop(self):
        rows = self.read()
        self.assertEqual([r["frame"] for r in rows], [6, 7, 8, 9])
        self.assertEqual([[x["step"] for x in r["regions"].values()] for r in rows],
                         [[None, None], [90, 0], [0, 60], [90, 60]])
        self.assertEqual(rows[-1]["regions"]["右"]["level"], 0)
        self.assertNotIn("gap", rows[0]["regions"]["左"])

    def test_other_and_plate(self):
        old = self.read(other=self.other, other_example="00.png")
        plate = self.read(plate=self.other / "06.png")
        self.assertEqual([r["regions"]["左"]["gap"] for r in old], [30, 60, 60, 30])
        self.assertEqual(old[-1]["regions"]["右"]["ref_step"], 0)
        self.assertNotIn("ref_step", plate[-1]["regions"]["右"])
        self.assertEqual(plate[1]["regions"]["右"]["gap"], 30)

    def test_mean_change_does_not_hide_motion(self):
        trace_all = trace(self.root, (6, 9), [("both", 0, 0, 2, 1)])
        self.assertEqual(trace_all["frames"][1]["regions"]["both"]["step"], 45)
        for f, color in [(6, "red"), (7, "blue")]:
            Image.new("RGB", (2, 1), color).save(self.root / f"f{f:04d}.png")
        self.assertEqual(self.read()[1]["regions"]["左"]["step"], 170)

    def test_bad_range_or_box(self):
        for span, boxes in [((7, 6), BOXES), ((6, 9), BOXES*2),
                            ((6, 9), [("a", 0, 0, 3, 1)]), ((6, 9), [("a", 1, 0, 0, 1)])]:
            with self.assertRaises(ValueError):
                trace(self.root, span, boxes)

    def test_missing_or_mismatched_reference(self):
        path = self.other / "08.png"
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.read(other=self.other, other_example="00.png")
        Image.new("L", (3, 1)).save(path)
        with self.assertRaises(ValueError):
            self.read(other=self.other, other_example="00.png")

    def test_transparent_and_traversal(self):
        for bad in ("../f0000.png", r"..\f0000.png", "Q:f0000.png", "f.png"):
            with self.assertRaises(ValueError):
                self.read(example=bad)
        Image.new("RGBA", (2, 1), (255, 0, 0, 0)).save(self.root / "f0008.png")
        with self.assertRaises(ValueError):
            self.read()


if __name__ == "__main__":
    unittest.main()
