"""Synthetic timestamp tests. Run python -B tests/test_reference_time.py -v."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "Unreal-VFX-skill/skills/unreal-vfx/scripts/map_reference_time.py"
tool = runpy.run_path(str(script))
convert = tool["map_reference"]


def report(*pts):
    return dict(time_base=[1, 1000], pts=list(pts), fps=[899, 20])


class ReferenceTime(unittest.TestCase):
    def test_irregular_reference_timing(self):
        # Synthetic lead-in; four measured source timestamps, not a capture.
        data = report(*range(242), 4868, 4896, 4935, 4963)
        result = convert(data, 24000, 30, (242, 0))
        rows = result["rows"]
        self.assertEqual(len(rows), 246)
        self.assertEqual([r["delta_ms"] for r in rows[242:]], [0, 28, 67, 95])
        self.assertEqual([r["sq_tick"] for r in rows[242:]], [0, 672, 1608, 2280])
        self.assertEqual(rows[245]["output_frame"], 3)
        self.assertEqual(rows[245]["error_ms"], 5)
        self.assertEqual(rows[244]["warnings"], ["short_interval", "no_output_sample"])
        self.assertIsNone(rows[-1]["duration_ms"])

    def test_nonzero_first_pts_and_shifted_anchor(self):
        data = report(850, 900, 950)
        rows = convert(data, 1000, 10)["rows"]
        self.assertEqual(rows[0]["source_ms"], 850)
        self.assertEqual(rows[0]["output_frame"], 0)
        self.assertEqual(rows[1]["output_frame"], 1)
        rows = convert(data, 1000, 10, [2, -100])["rows"]
        self.assertEqual([r["sq_tick"] for r in rows], [-200, -150, -100])
        self.assertEqual([r["output_frame"] for r in rows], [-2, -1, -1])

    def test_exact_fractional_rates_and_large_pts(self):
        first = -(2**53 + 101)
        data = dict(time_base=[1, 90000], pts=[first, first + 3003, first + 3003 * 100000])
        rows = convert(data, "60000/1001", "30000/1001")["rows"]
        self.assertEqual([r["output_frame"] for r in rows], [0, 1, 100000])
        self.assertEqual([r["sq_tick"] for r in rows], [0, 2, 200000])
        self.assertTrue(all(r["error_ms"] == 0 and not r["warnings"] for r in rows))

    def test_collision_and_half_open_interval(self):
        result = convert(report(0, 25, 40, 80), 10, 25)
        a, b, c, d = result["rows"]
        self.assertIn("short_interval", a["warnings"])
        self.assertNotIn("no_output_sample", a["warnings"])
        self.assertIn("no_output_sample", b["warnings"])
        self.assertIn("tick_changes_frame", b["warnings"])
        self.assertEqual(b["tick_error_ms"], -25)
        self.assertIn("shared_frame", c["warnings"])
        self.assertNotIn("short_interval", c["warnings"])
        self.assertEqual(result["warning_counts"]["shared_tick"], 3)
        self.assertEqual(result["warning_counts"]["shared_frame"], 2)
        self.assertIsNone(d["duration_ms"])

    def test_single_frame_and_bad_inputs(self):
        self.assertEqual(convert(report(-10), "24", "24")["rows"][0]["warnings"], [])
        for data in (None, {}, report(), report(1, 1), report(5, 4), report(1.5), report(True),
                     dict(pts=[0], time_base=[1, 0]), dict(pts=[0], time_base=[False, 10])):
            with self.subTest(data=data), self.assertRaises(ValueError):
                convert(data, 24000, 60)
        for bad in (0, -1, "30/0", "nan", "1/2/3", True):
            with self.subTest(rate=bad), self.assertRaises(ValueError):
                convert(report(1), bad, 60)
        for anchor in ((-1, 0), (1, 10), (0, False), (0,), None):
            with self.subTest(anchor=anchor), self.assertRaises(ValueError):
                convert(report(1), 24000, 60, anchor)

    def test_cli_with_powershell_report_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reference.json"
            raw = json.dumps(report(4868, 4963)).encode("utf-16")
            path.write_bytes(raw)
            args = [str(script), str(path), "--tick-rate", "24000", "--fps", "30", "--anchor", "0", "0"]
            out = StringIO()
            with patch.object(sys, "argv", args), redirect_stdout(out):
                self.assertEqual(tool["main"](), 0)
            self.assertEqual(json.loads(out.getvalue())["rows"][1]["delta_ms"], 95)
            self.assertEqual(path.read_bytes(), raw)
            path.write_text("not json", encoding="utf-8")
            with patch.object(sys, "argv", args), redirect_stderr(StringIO()):
                self.assertEqual(tool["main"](), 2)


if __name__ == "__main__":
    unittest.main()
