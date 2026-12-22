"""Offline fixtures exercise trial guidance and additive checks without an Unreal project."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

base=runpy.run_path(str(Path(__file__).with_name('test_astra.py')))
gate=base['gate']
arc=base['ARC']


def reference():
    return dict(base['sequence'](),approach='reference')


def gap():
    return dict(source="同一份离线测试片，30 fps",frames=[6,8],
                observation="远端缺口脱开后还越过了梁柱",owner=arc,
                motion=["detach"],specialties={"fx-breakup":"窄片离开边界"})


class Transfer(unittest.TestCase):
    def test_route_uses_intent_without_invoking_a_write(self):
        for mode in ('reference','creative','named','sketch','standard','mixed'):
            e=dict(base['sequence'](),approach=mode)
            if mode=='mixed':e['sources']=['sketch','reference']
            before=deepcopy(e)
            r=gate.plan_for(e,True)
            self.assertEqual(e,before)
            self.assertEqual(r['trial']['method'],mode)
            self.assertEqual((r['trial']['hold'],r['trial']['check']),(e['keep'],e['criterion']))
            self.assertFalse(r['write_permit'])
            self.assertTrue({'particle-variation','trace-regions'} <=set(r['recommended']))
            self.assertFalse({'particle-variation','trace-regions'} &set(r['required']))

    def test_no_activation_from_analysis(self):
        with self.assertRaises(gate.Stop):gate.plan_for(dict(reference(),read_only=True),True)
        with self.assertRaises(gate.Stop):gate.plan_for(dict(reference(),invocation=dict(authorized=False)),True)

    def test_only_existing_placements_are_rechecked(self):
        p=base['resolved'](reference())
        before=deepcopy(p)
        for q,stage in (({},'solo'),({'result':'retry'},'retry'),({'result':'revisit'},'revisit')):
            a=gate.art_focus(p,arc,q)['trial']
            self.assertEqual(a['stage'],stage)
            self.assertEqual(a['repeat_cues'],['A1','A2'])
            self.assertNotIn('repeat_cues',gate.art_focus(p,base['RING'],q)['trial'])
        self.assertEqual(p,before)

    def test_static_local_and_repair(self):
        for e,method in [(base['asset'](),'still'),(base['local']("Opacity"),'local')]:
            r=gate.plan_for(e,True)
            self.assertEqual(r['trial']['method'],method)
            self.assertNotIn('if_grouped',r['trial'])
            self.assertNotIn('trace-regions',r['recommended'])
        for q in ({'repair':True},{'result':'unverified'}):
            self.assertNotIn('trial',gate.art_focus(base['resolved'](reference()),arc,q))

    def test_reference_adds_evidence_only(self):
        p=base['resolved'](reference())
        original=deepcopy(p)
        gate.verify_reference(p,dict(step='iterate',reference_check=gap()))
        delta={k for k in p if p[k]!=original.get(k)}
        self.assertEqual(delta,{'motion','specialties','reference_checks'})
        self.assertEqual(p['motion'],original['motion']+['detach'])
        self.assertEqual(p['specialties'],{**original['specialties'],**gap()['specialties']})
        self.assertEqual(p['reference_checks'],[gap()])
        with self.assertRaises(gate.Stop):gate.rule_hashes(p)
        with self.assertRaises(gate.Stop):gate.verify_reference(p,dict(step='iterate',reference_check=gap()))

    def test_rejects_added_rights_or_unknowns(self):
        for patch in [dict(cues={}),dict(owner="External"),dict(motion=['model']),
                      dict(motion=['loop']),dict(frames=[8,7]),dict(frames=[True,8]),
                      dict(specialties={"fx-trail":"偷换"}),dict(specialties={}),
                      dict(observation=""),dict(source=""),dict(motion=[])]:
            p=base['resolved'](reference())
            original=deepcopy(p)
            with self.assertRaises(gate.Stop):gate.verify_reference(p,dict(step='iterate',reference_check=dict(gap(),**patch)))
            self.assertEqual(original,p)

    def test_other_system_cannot_cover_missing_motion(self):
        p=base['resolved'](reference())
        gate.verify_reference(p,dict(step='iterate',reference_check=dict(gap(),owner=base['RING'])))
        r=base['readback'](p,'trial')
        gate.emitter_manifest(p,r,arc)
        with self.assertRaisesRegex(gate.Stop,'来自该系统'):
            gate.check_inventory(p,r,p['systems'])
        p=base['resolved'](reference())
        p['motion'].remove("surface")
        extra=dict(gap(),owner=base['RING'],motion=["surface"],specialties={})
        gate.verify_reference(p,dict(step='iterate',reference_check=extra))
        r=base['readback'](p,'trial')
        gate.check_inventory(p,r,p['systems'])
        for item in r['systems'][base['RING']]['emitters'].values():
            for renderer in item['renderers'].values():
                for layer in renderer['layers'].values():layer['mode']='steady'
        with self.assertRaisesRegex(gate.Stop,'来自该系统'):
            gate.check_inventory(p,r,p['systems'])

    def test_solo_adds_checks_only_on_current_retry(self):
        h=base['Cases']()
        h.setUp()
        self.addCleanup(h.doCleanups)
        h.start(reference())
        gate.claim(h.work,'main','TEST-ONLY')
        before=gate.load(h.work)
        event=dict(reference_check=gap(),read=['fx-breakup'])
        for result,patch in [('pass',{}),('unverified',{}),('retry',dict(adjust={})),
                      ('retry',dict(read=[])),('retry',dict(matched=False)),
                      ('retry',dict(reference_check=dict(gap(),owner=base['RING']))),
                      ('retry',dict(reference_check=dict(gap(),owner='InkBody')))]:
            with self.assertRaises(gate.Stop):h.solo(result,event=dict(event,**patch))
            self.assertEqual(before,gate.load(h.work))
        h.solo('retry',event=event)
        st=gate.load(h.work)
        self.assertNotEqual(st['ticket'],before['ticket'])
        self.assertEqual(st['batch'],before['batch'])
        self.assertEqual(st['current_system'],arc)
        self.assertIn('detach',st['plan']['motion'])
        self.assertIn('fx-breakup',st['plan']['read'])
        old=base['readback'](before['plan'],st['batch'])['systems'][arc]
        with self.assertRaisesRegex(gate.Stop,'来自该系统'):h.solo(proof=dict(systems={arc:old}))
        h.review_all()
        origin=lambda ev:ev.update(origin_source="取原片 F6 缺口的发射点和世界空间变换")
        h.send(edit_event=origin)
        self.assertEqual(h.send(True,edit_event=origin)['phase'],'done')

    def test_no_reference_bypass(self):
        for e in (base['local']("Opacity"),base['sequence'](),dict(base['asset'](),approach='reference')):
            with self.assertRaises(gate.Stop):
                gate.verify_reference(base['resolved'](e),dict(step='iterate',reference_check=gap()))
        for event in (dict(step='solo'),dict(step='main'),dict(step='iterate',adjust={})):
            with self.assertRaises(gate.Stop):
                gate.verify_reference(base['resolved'](reference()),dict(event,reference_check=gap()))

    def test_reference_trial_requires_new_read_and_replay(self):
        h=base['Cases']()
        h.setUp()
        self.addCleanup(h.doCleanups)
        h.start(reference())
        old=gate.claim(h.work,'main','TEST-ONLY')
        h.review_all()
        st=gate.load(h.work)
        r=base['readback'](st['plan'],st['batch'])
        r['conflict']=False
        views=[]
        for i in (0,1):
            f=h.work/('ref-check-%d.png'%i)
            base['pattern'].save_mask(f,8,8,bytes([255*i])*64)
            views.append(f.name)
        event=dict(step='iterate',target='TEST-ONLY',proof=h.put(r).name,
                   views=views,reference_check=gap(),observed='主形停下，薄片没有越过梁柱',
                   reason='追加同一原片的离体观察')
        with self.assertRaisesRegex(gate.Stop,"fx-breakup"):gate.submit(h.put(event))
        self.assertNotIn("detach",gate.load(h.work)['plan']['motion'])
        event['read']=['fx-breakup']
        self.assertEqual(gate.submit(h.put(event))['phase'],'main')
        new=gate.claim(h.work,'main','TEST-ONLY')
        self.assertNotEqual(old,new)
        self.assertEqual(gate.load(h.work)['current_system'],arc)
        with self.assertRaises(gate.Stop):h.send(auto_solo=False)
        h.review_all()
        with self.assertRaises(gate.Stop):h.send()
        origin=lambda ev:ev.update(origin_source="薄片从第 6 帧的形体缺口向世界空间飞出")
        h.send(edit_event=origin)
        self.assertEqual(h.send(True,edit_event=origin)['phase'],'done')

if __name__=='__main__':
    unittest.main()