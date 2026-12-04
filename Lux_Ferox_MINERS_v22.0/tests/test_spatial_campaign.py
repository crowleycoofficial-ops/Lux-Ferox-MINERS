import json, tempfile, unittest
from pathlib import Path
import numpy as np
from morphospatia import engine as m
from morphostasis import engine as s
from spatial_veritas import engine as v
from spatial_veritas.campaign import campaign

class SpatialCampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=m.run(m.P);cls.b=s.run(s.P);cls.c=v.run(v.P)
    def test_requests(self):
        for i,e in [(40,m),(41,s),(42,v)]:
            self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/f'examples/lot{i}/request.json').read_text()),e.P)
    def test_invalid_requests(self):
        for e in (m,s,v):
            for bad in (None,{},dict(e.P,extra=1)):
                with self.assertRaises(ValueError):e.validate(bad)
    def test_invalid_profile(self):
        with self.assertRaises(ValueError):m.initial(24,'other')
    def test_invalid_grid(self):
        with self.assertRaises(ValueError):s.simulate('mode2',96,.01)
    def test_linear_count(self):self.assertEqual(len(self.a['experiments']),8)
    def test_linear_reference(self):self.assertLess(self.a['metrics']['max_sampled_error'],1e-6)
    def test_discrete_unstable_modes(self):self.assertEqual(self.a['metrics']['unstable_modes_differential'],[2,3,4])
    def test_equal_diffusion(self):self.assertEqual(self.a['metrics']['unstable_modes_equal'],[])
    def test_uniform_decays(self):self.assertLess(self.a['experiments'][0]['history'][-1]['rms'],1e-8)
    def test_mode2_growth(self):self.assertGreater(self.a['experiments'][1]['history'][-1]['rms'],1)
    def test_mode3_growth(self):self.assertGreater(self.a['experiments'][2]['history'][-1]['rms'],.5)
    def test_zero_invariant(self):np.testing.assert_array_equal(m.step(np.zeros((2,24)),(.05,1.),.02,True),0.)
    def test_nonlinear_count(self):self.assertEqual(len(self.b['experiments']),8)
    def test_saturation(self):
        self.assertLess(self.b['metrics']['nonlinear_mixed_rms'],.5)
        self.assertGreater(self.b['metrics']['linear_mixed_rms'],100)
    def test_nonlinear_uniform(self):self.assertLess(self.b['experiments'][0]['final_rms'],1e-10)
    def test_equal_diffusion_nonlinear(self):self.assertLess(self.b['metrics']['equal_diffusion_mixed_rms'],1e-10)
    def test_translation(self):self.assertLess(self.b['metrics']['translation_error'],1e-12)
    def test_modes_distinct(self):
        self.assertEqual([r['dominant_nonzero_mode'] for r in self.b['experiments'][1:4]],[2,3,4])
    def test_finite_states(self):
        for r in self.b['experiments']:self.assertTrue(np.isfinite(r['final']).all())
    def test_continuum_unstable_modes(self):self.assertEqual(self.c['metrics']['continuum_unstable_modes'],[2,3])
    def test_grid_sign_change(self):
        g=self.c['metrics']['mode4_growth']
        self.assertGreater(g['24'],0);self.assertLess(g['96'],0);self.assertLess(g['continuum'],0)
    def test_temporal_refinement(self):
        for r in self.c['comparisons']:
            self.assertLess(r['time_error_24'],1e-9);self.assertLess(r['time_error_48'],1e-9)
    def test_spatial_difference(self):
        r=self.c['comparisons'][1]
        self.assertGreater(r['space_difference_at_dt_001'],.04)
        self.assertLess(r['runs'][2]['final_rms'],r['runs'][0]['final_rms']/4)
    def test_mode2_spatial_difference(self):self.assertLess(self.c['comparisons'][0]['space_difference_at_dt_001'],.01)
    def test_grid_residue(self):self.assertTrue(any(x['kind']=='GRID_INDUCED_LINEAR_INSTABILITY' for x in self.c['residues']))
    def test_report_json(self):
        for r in (self.a,self.b,self.c):self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),r)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=campaign(d)
            for name in ('morphospatia','morphostasis','spatial_veritas'):
                self.assertEqual(r['integrity'][name+'_reports'],1)
                self.assertEqual(r['integrity'][name+'_replay'],'PASS')
            for receipt in r['receipts']:
                self.assertTrue(receipt['repeat']['reused']);self.assertEqual(receipt['repeat']['cost_units'],0)
                self.assertEqual(receipt['first']['head'],receipt['repeat']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=m.MorphospatiaWorld(Path(d)/'w.db');g=w.init(10)
            w.run_morphospatia('main',g,m.P)
            with self.assertRaises(ValueError):w.run_morphospatia('main',g,m.P)
