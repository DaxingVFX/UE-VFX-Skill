"""Check optional advice without contacting UE or the network."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

base=runpy.run_path(str(Path(__file__).with_name('test_astra.py')))
gate=base["gate"]


class ReviewAdvice(unittest.TestCase):
    def test_timing_guide_is_optional(self):
        for kind in ('reference','mixed'):
            event=dict(base['asset'](),motion=['surface'],approach=kind)
            if kind=='mixed':
                event.update(sources=['standard','reference'])
            before=deepcopy(event)
            route=gate.plan_for(event,True)
            self.assertIn('reference-time',route['recommended'])
            self.assertNotIn('reference-time',route['required'])
            self.assertNotIn('reference-time',base['resolved'](event).get('read',[]))
            self.assertEqual(before,event)

    def test_no_unrelated_timing_task(self):
        for e in (base['sequence'](),dict(base['asset'](),motion=['static'],approach='reference')):
            self.assertNotIn('reference-time',base['routed_docs'](e))

    def test_evidence_and_repair_before_exploration(self):
        plan=base['resolved'](base['sequence']())
        for flags in ({},{'repair':True,'result':'retry'},{'result':'unverified'}):
            self.assertNotIn('review',gate.art_focus(plan,base['ARC'],flags))
        local=base['resolved'](base['local']('Exit',motion=['surface']))
        self.assertNotIn('review',gate.art_focus(local,base['ARC'],{'result':'retry'}))

    def test_review_never_changes_plan(self):
        plan=base['resolved'](base['sequence']())
        before=deepcopy(plan)
        for kind in ('retry','revisit'):
            focus=gate.art_focus(plan,base['ARC'],{'result':kind})
            self.assertEqual(focus['review']['guide'],'workflow/iteration')
            self.assertIn('禁止外传',focus['review']['hint'])
            self.assertEqual(plan,before)

if __name__=='__main__':
    unittest.main()
