"""Offline regression tests with synthetic data. Run python -B -m unittest discover -s tests."""
import base64
import json
from pathlib import Path
import runpy
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "Unreal-VFX-skill/skills/unreal-vfx"
gate = runpy.run_path(str(SKILL / "scripts/workflow_gate.py"))
Stop = gate["Stop"]
TARGET = "MI_GateFixture"
CONTROL = TARGET + ".Brightness"


class WorkflowGateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.serial = 0
        # 1x1 PNG fixture for the gate's file checks, never a UE capture.
        (self.root / "fixture.png").write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
            "+A8AAQUBAScY42YAAAAASUVORK5CYII="
        ))

    def record(self, **data):
        self.serial += 1
        name = f"test-{self.serial}.json"
        (self.root / name).write_text(json.dumps(dict(target=TARGET, **data)), encoding="utf8")
        return name

    def submit(self, step, **fields):
        return gate["submit"](self.root / self.record(step=step, **fields))

    def claim(self, phase):
        return gate["claim"](self.root, phase, TARGET)["batch"]

    def state(self):
        return gate["load"](self.root)

    def start(self, scope="new", **options):
        entry = dict(
            target=TARGET, scope=scope, deliver="asset", context="Isolated fixture",
            geometry={},
            invocation=dict(authorized=True, source="Synthetic fixture only: adjust the test material"),
            goal="Set brightness", keep="Shape", criterion="One white pixel",
            approach="reference", basis="Static swatch", asset_plan="Set Brightness to 1",
            material="existing", primary=[CONTROL], systems=[], no_ns="Material only",
            specialties={"element-light": "White swatch", "fx-form": "Single pixel"},
            motion=["static"], before=self.record(state={"Brightness": 0}, conflict=False),
        )
        entry.update(options)
        route = gate["plan_for"](entry, preview=True)
        self.assertFalse(route["write_permit"])
        self.assertEqual(self.state()["phase"], "start")
        entry.pop("target")
        self.submit("start", read=route["required"], **entry)
        return route

    def check(self, step, batch, **flags):
        proof = dict(state={"Brightness": 1}, changed=[CONTROL], protected_ok=True,
                     bindings_ok=True, structure_unchanged=True)
        if step == "finish":
            proof.update(saved=True, reopened=True)
        if batch is not None:
            proof["batch"] = batch
        proof.update(flags)
        view = "fixture.png"
        observations = {
            key: dict(control=CONTROL, at="Frame 1", result=result, view=view)
            for key, result in [("element-light", "Full luminance"), ("fx-form", "Size unchanged")]
        }
        return self.submit(
            step, proof=self.record(**proof), matched=True, observed="White pixel",
            control=CONTROL, views=[view], specialties=observations, checks={"static": "One pixel"},
            extras=[], extra_plan={}, reason="No secondary layer", no_more_changes=True,
            handoff="Brightness set to 1 in test fixture",
        )

    def reject_foreign(self, step, batch):
        before = self.state()
        with self.assertRaises(Stop) as exc:
            self.check(step, batch, protected_ok=False)
        after = self.state()
        self.assertEqual((after["phase"], after["seq"]), (before["phase"], before["seq"]))
        self.assertEqual(after, before)
        self.assertIn("批次不符", str(exc.exception))

    def test_old_batch_after_repair_does_not_reblock_main(self):
        self.start()
        old = self.claim("main")
        with self.assertRaisesRegex(Stop, "受保护项"):
            self.check("main", old, protected_ok=False)
        self.assertEqual(self.state()["phase"], "blocked")
        with self.assertRaises(Stop):
            self.claim("repair")
        after = self.record(batch=old, state={"Brightness": 0}, conflict=False)
        self.submit("inspect", after=after, delta="Wrong property", repair_only="Restore property")
        current = self.claim("repair")
        self.assertNotEqual(current, old)
        self.reject_foreign("main", old)
        self.check("main", current)
        self.assertEqual(self.check("finish", current)["phase"], "done")

    def test_missing_batch_cannot_block_local_review(self):
        self.start("local")
        current = self.claim("local")
        self.reject_foreign("finish", None)
        with self.assertRaises(Stop):
            self.claim("local")
        self.assertEqual(self.check("finish", current)["phase"], "done")

    def test_stale_finish_without_additional_work(self):
        self.start("revise")
        current = self.claim("main")
        self.check("main", current)
        self.reject_foreign("finish", "stale")
        self.assertEqual(self.check("finish", current)["phase"], "done")

    def test_current_finish_fault_still_blocks(self):
        self.start("local")
        current = self.claim("local")
        with self.assertRaisesRegex(Stop, "写入冲突"):
            self.check("finish", current, conflict=True)
        self.assertEqual(self.state()["phase"], "blocked")

    def test_no_skipping_or_incomplete_proof(self):
        self.start()
        with self.assertRaises(Stop):
            self.claim("details")
        current = self.claim("main")
        with self.assertRaises(Stop):
            self.check("finish", current)
        with self.assertRaises(Stop):
            self.submit("main")
        self.check("main", current)
        with self.assertRaisesRegex(Stop, "重开"):
            self.check("finish", current, reopened=False)
        self.assertEqual(self.check("finish", current)["phase"], "done")

    def test_route_boundaries(self):
        with self.assertRaisesRegex(Stop, "只读"):
            self.start(read_only=True)
        with self.assertRaisesRegex(Stop, "local_owner"):
            self.start("local", primary=[CONTROL, "Opacity"])
        route = self.start("revise", approach="mixed", sources=["reference", "sketch"],
                           adaptation="Reuse material")
        # The Astra route separates required reading from topic-specific references.
        self.assertIn("workflow/adapt", route["required"])
        self.assertTrue({"reference-match", "art/sketch", "scene"} <= set(route["recommended"]))


if __name__ == "__main__":
    unittest.main()
