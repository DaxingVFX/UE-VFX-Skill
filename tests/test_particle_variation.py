"""Run in a copy of the release with python -B tests/test_particle_variation.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Unreal-VFX-skill/skills/unreal-vfx/scripts'))
from particle_variation import analyze
sys.path.pop(0)


def sample(*rows, **options):
    cache = {'fixed': {str(i): {'group': row} for i, row in enumerate(rows)}}
    return list(analyze(cache, 'group', **options)['samples'].values())[-1]


class Variation(unittest.TestCase):
    def test_spread_size_and_locked_progress(self):
        r = sample(dict(times=[.2] * 3, sizes=[[3, 3], [5, 5], [7, 7]],
                        opacity=[.4] * 3, prog=[.38] * 3))
        self.assertEqual(r['observed']['sizes.w']['distinct'], 3)
        self.assertEqual(set(r['shared_by_all']), {'opacity', 'prog', 'aspect', 'times'})
        self.assertNotIn('cell_est', r)

    def test_actual_cells_not_replaced_by_hypothesis(self):
        r = sample(dict(times=[0, 0], prog=[.38, .39], cell=[5, 6]), tiles=16)
        self.assertEqual(r['cell_est']['distinct'], 1)
        self.assertEqual(r['cell']['distinct'], 2)

    def test_last_tile_clamped(self):
        r = sample(dict(times=[0, 0], prog=[.99, 1]), tiles=16)
        self.assertEqual(r['cell_est']['distinct'], 1)

    def test_age_is_not_age_fraction(self):
        r = sample(dict(times=[1, 1, 2], lifetime=[2, 4, 4],
                        opacity=[.5, .25, .5], base_alpha=[1, 1, 1]))
        self.assertEqual(r['largest_equal_times']['distinct']['opacity'], 2)
        self.assertEqual(r['largest_equal_age_fraction']['distinct']['opacity'], 1)
        self.assertIn('base_alpha', r['shared_by_all'])

    def test_angles_are_circular(self):
        m = sample(dict(times=[.1] * 3, rot=[359, -1, 1]))['observed']['rot']
        self.assertEqual(m['arc_deg'], 2)
        self.assertEqual(m['distinct'], 2)

    def test_age_group_excludes_outliers_and_reports_arc_in_degrees(self):
        r = sample(dict(times=[1, 1, 2], lifetime=[2, 2, 3], rot=[359.9, .1, 180],
                        opacity=[.5001, .5002, .8], variant=['p', 'q', 'r']))
        for key in ('largest_equal_times', 'largest_equal_age_fraction'):
            g = r[key]
            self.assertEqual(g['distinct']['opacity'], 2)
            self.assertEqual(g['ranges']['opacity'], [.5001, .5002])
            self.assertEqual(g['ranges']['rot'], [.1, 359.9])
            self.assertAlmostEqual(g['rot_arc_deg'], .2)
            self.assertNotIn('variant', g['ranges'])

    def test_missing_angle_is_not_zero_degrees(self):
        g = sample(dict(times=[1, 1], rot=[], prog=[.41, .42]))['largest_equal_times']
        self.assertEqual(g['ranges']['prog'], [.41, .42])
        self.assertNotIn('rot_arc_deg', g)

    def test_uniform_tint_does_not_imply_uniform_alpha(self):
        r = sample(dict(times=[1, 1], rgb=[[.9, .9, 1]] * 2, opacity=[.3, .8],
                        base_alpha=[.5, 1], base_rgb=[], ids=[]))
        self.assertTrue({'rgb.r', 'rgb.g', 'rgb.b'} <= set(r['shared_by_all']))
        self.assertEqual(r['observed']['opacity']['distinct'], 2)
        self.assertNotIn('base_rgb.r', r['observed'])
        self.assertIsNone(r['from_previous_sample'])

    def test_color_scale_can_erase_birth_variation(self):
        r = sample(dict(times=[1, 1], rgb=[[1, 1, 1], [.7, .7, .8]],
                        base_alpha=[.5, 1], opacity=[.3, .3]))
        self.assertEqual(r['observed']['rgb.b']['distinct'], 2)
        self.assertIn('opacity', r['shared_by_all'])
        self.assertNotIn('base_alpha', r['shared_by_all'])

    def test_reordering_birth_and_death(self):
        r = sample(dict(times=[1, 1, 1], ids=['A', 'B', 'C'], rot=[359, 200, 1]),
                   dict(times=[1.5, .1, 1.5], ids=['C', 'D', 'A'], rot=[359, 90, 1]))
        d = r['from_previous_sample']
        self.assertEqual((d['shared'], d['left'], d['new']), (2, 1, 1))
        self.assertEqual(d['short_arc_deg_s']['range'], [-4, 4])

    def test_never_infer_ids_from_array_order(self):
        r = sample(dict(times=[1, 1], rot=[25, 50]),
                   dict(times=[2, 2], rot=[50, 25], omega=[]))
        self.assertIsNone(r['from_previous_sample'])
        self.assertNotIn('omega', r['observed'])

    def test_stale_sample_does_not_imply_zero_spin(self):
        a = dict(times=[.217, .217], rot=[15, -20], ids=[0, 1])
        d = sample(a, a)['from_previous_sample']
        self.assertEqual(d['same_age_skipped'], 2)
        self.assertNotIn('short_arc_deg_s', d)
        b = dict(times=[.217, .25], rot=[15, -20.33], ids=[0, 1])
        d = sample(a, b)['from_previous_sample']
        self.assertEqual(d['short_arc_deg_s']['n'], 1)
        self.assertAlmostEqual(d['short_arc_deg_s']['range'][0], -10)

    def test_nearly_stationary_despite_different_start_angles(self):
        a = dict(times=[.58, .58], rot=[83, -68], ids=[0, 1])
        b = dict(times=[.58+1/30, .58+1/30], rot=[83.005, -68.001], ids=[0, 1])
        d = sample(a, b)['from_previous_sample']
        self.assertAlmostEqual(d['short_arc_deg_s']['range'][1], .15)
        self.assertAlmostEqual(d['abs_delta_deg'][1], .005)

    def test_id_reset(self):
        with self.assertRaises(ValueError):
            sample(dict(times=[1], ids=[0]), dict(times=[.2], ids=[0]))

    def test_zero_and_single_particle_no_lock_claim(self):
        for r in [sample(dict(times=[])), sample(dict(times=[0], variant=['rune']))]:
            self.assertNotIn('shared_by_all', r)

    def test_missing_and_invalid(self):
        for bad in [dict(times=[0, 1], ids=['a', 'a']), dict(times=[0, 1], opacity=[1]),
                    dict(times=[0], rot=[float('nan')]), dict(times=[0], sizes=[[1]]),
                    dict(times=[0], lifetime=[0]), dict(times=[False]), {}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                sample(bad)
        with self.assertRaises(ValueError):
            sample(dict(times=[0]), frames=[51])

    def test_non_normalized_progress_requires_explicit_remap(self):
        with self.assertRaises(ValueError):
            sample(dict(times=[0], prog=[4]), tiles=8)
        self.assertEqual(sample(dict(times=[0], prog=[4]))['observed']['prog']['range'], [4, 4])


if __name__ == '__main__':
    unittest.main()
