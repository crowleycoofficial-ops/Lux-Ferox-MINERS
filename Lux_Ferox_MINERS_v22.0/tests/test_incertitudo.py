import json, math, tempfile, unittest
from fractions import Fraction
from pathlib import Path
from incertitudo.engine import (run, validate, ratio_bounds, bounds, quantile, sample_inputs,
    exact_excess, refinement, MODES, C_RANGE, G_RANGE, IncertitudoWorld)
from incertitudo.demo import demo

P={'dependence':'independent','samples':256,'seed':33}

class IncertitudoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r={m:run({**P,'dependence':m}) for m in MODES}
    def test_rate_exact(self):
        self.assertEqual(ratio_bounds(),(Fraction(3,5500),Fraction(11,13500)))
    def test_tau_exact(self): self.assertEqual(bounds()['tau_s_exact'],[[13500,11],[5500,3]])
    def test_heat_flow_exact(self): self.assertEqual(bounds()['initial_heat_flow_W_exact'],[1440,1760])
    def test_support_endpoints(self):
        a,b=bounds()['final_excess_K']; self.assertAlmostEqual(a,exact_excess(108000,88)); self.assertAlmostEqual(b,exact_excess(132000,72))
    def test_nominal(self): self.assertAlmostEqual(self.r['independent']['metrics']['nominal_excess_K'],20*math.exp(-1.2))
    def test_support(self):
        a,b=bounds()['final_excess_K']
        for r in self.r.values():
            for x in r['observations']: self.assertTrue(a<=x['final_excess_K']<=b)
    def test_uniform_marginal_ranges(self):
        for m in MODES:
            for c,g in sample_inputs({**P,'dependence':m}):
                self.assertTrue(C_RANGE[0]<=c<=C_RANGE[1]); self.assertTrue(G_RANGE[0]<=g<=G_RANGE[1])
    def test_same_rank(self):
        for c,g in sample_inputs({**P,'dependence':'same_rank'}): self.assertAlmostEqual(g/c,80/120000,places=14)
        self.assertLess(self.r['same_rank']['metrics']['sample_sd_K'],1e-12)
    def test_opposite_rank(self):
        for c,g in sample_inputs({**P,'dependence':'opposite_rank'}): self.assertAlmostEqual((c-108000)/24000+(g-72)/16,1)
    def test_quantile(self): self.assertEqual(quantile([9,1,5],.25),3)
    def test_refinement(self):
        err=[r['absolute_error_K'] for r in refinement()]; self.assertTrue(all(b<a for a,b in zip(err,err[1:]))); self.assertLess(err[-1],.003)
    def test_energy(self):
        for r in self.r.values(): self.assertLess(r['metrics']['max_balance_J'],1e-7); self.assertLess(r['metrics']['max_crosscheck_K'],1e-10)
    def test_sensitivity(self):
        m=self.r['independent']['metrics']; self.assertAlmostEqual(m['dimensionless_elasticity_C'],1.2); self.assertAlmostEqual(m['dimensionless_elasticity_G'],-1.2)
    def test_sampling_se(self):
        m=self.r['independent']['metrics']; self.assertAlmostEqual(m['mean_sampling_se_independent_draws_K'],m['sample_sd_K']/16)
    def test_reproducibility(self): self.assertEqual(self.r['independent'],run(P))
    def test_nested_samples(self): self.assertEqual(list(sample_inputs(P)),list(sample_inputs({**P,'samples':1024}))[:256])
    def test_invalid(self):
        for p in ({},{**P,'samples':True},{**P,'seed':-1},{**P,'dependence':'unknown'},{**P,'samples':4097}):
            with self.assertRaises((ValueError,TypeError)): validate(p)
    def test_no_physical_validation(self):
        for r in self.r.values(): self.assertFalse(r['physical_validation']); self.assertIn('PARAMETER_SUPPORT_UNCALIBRATED',[x['kind'] for x in r['residues']])
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            w=IncertitudoWorld(Path(d)/'w.db'); g=w.init(10000); a=w.run_incertitudo('main',g,P); b=w.run_incertitudo('main',a['head'],P)
            self.assertTrue(b['reused']); self.assertEqual(a['report'],b['report']); self.assertEqual(w.verify_incertitudo()['incertitudo_reports'],1)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=IncertitudoWorld(Path(d)/'w.db'); g=w.init(100)
            with self.assertRaises(ValueError): w.run_incertitudo('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d); self.assertEqual(len(r['variants']),9); self.assertEqual(r['integrity']['incertitudo_reports'],9)
    def test_request(self): self.assertEqual(validate(json.loads((Path(__file__).resolve().parents[1]/'examples/lot33/request.json').read_text())),{**P,'samples':1024})
