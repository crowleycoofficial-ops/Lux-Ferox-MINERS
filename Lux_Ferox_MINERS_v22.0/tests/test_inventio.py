import json, math, tempfile, unittest
from pathlib import Path
from inventio.engine import run, validate, predictions, entropy, DESIGNS, HYPOTHESES, InventioWorld
from inventio.demo import demo
P={'design':'mixed','truth':'A','seed':34}
class InventioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table=predictions(); cls.reports={d:run({**P,'design':d}) for d in DESIGNS}
    def test_entropy(self): self.assertAlmostEqual(entropy([.5,.5]),1)
    def test_entropy_zero(self): self.assertEqual(entropy([0,1]),0)
    def test_temperature_ambiguity(self):
        for s in ('early_temperature','late_temperature'): self.assertAlmostEqual(self.table[s]['means']['A'],self.table[s]['means']['B'],places=12)
    def test_heat_distinguishes(self): self.assertGreater(self.table['late_heat']['means']['A'],self.table['late_heat']['means']['B'])
    def test_probabilities(self):
        for s in self.table.values():
            for v in s['p_one'].values(): self.assertTrue(0<=v<=1)
    def test_balance(self):
        for s in self.table.values():
            for v in s['balance_J'].values(): self.assertLess(abs(v),1e-7)
    def test_outcome_mass(self):
        for r in self.reports.values(): self.assertAlmostEqual(sum(o['probability'] for o in r['outcomes']),1)
    def test_posterior_normalization(self):
        for r in self.reports.values():
            for o in r['outcomes']:
                if o['posterior'] is not None: self.assertAlmostEqual(sum(o['posterior'].values()),1)
    def test_equal_budgets(self):
        for r in self.reports.values(): self.assertEqual(r['metrics']['observations'],6); self.assertEqual(len(r['outcomes']),64)
    def test_information_bounds(self):
        for r in self.reports.values(): self.assertTrue(0<=r['metrics']['expected_information_gain_bits']<=math.log2(3))
    def test_information_comparison(self):
        g={k:v['metrics']['expected_information_gain_bits'] for k,v in self.reports.items()}; self.assertGreater(g['mixed'],g['repeat']); self.assertGreater(g['repeat'],g['diverse_temperature'])
    def test_equivalent_pairs(self):
        self.assertIn(['A','B'],self.reports['repeat']['metrics']['observationally_equivalent_pairs']); self.assertEqual(self.reports['mixed']['metrics']['observationally_equivalent_pairs'],[])
    def test_all_temperature_outcomes_ambiguous(self):
        for d in ('repeat','diverse_temperature'):
            for o in self.reports[d]['outcomes']:
                if o['posterior']: self.assertAlmostEqual(o['posterior']['A'],o['posterior']['B'])
    def test_accuracy(self):
        for r in self.reports.values(): self.assertTrue(1/3<=r['metrics']['expected_map_accuracy']<=1)
    def test_expected_vs_realized(self):
        for h in HYPOTHESES:
            r=run({**P,'truth':h}); self.assertEqual(r['metrics']['expected_information_gain_bits'],self.reports['mixed']['metrics']['expected_information_gain_bits'])
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_seed_variation(self): self.assertNotEqual(run(P)['observations'],run({**P,'seed':35})['observations'])
    def test_invalid(self):
        for p in ({},{**P,'seed':True},{**P,'seed':-1},{**P,'truth':'D'},{**P,'design':'other'},{**P,'extra':0}):
            with self.assertRaises((ValueError,TypeError)): validate(p)
    def test_no_physical_validation(self): self.assertFalse(run(P)['physical_validation']); self.assertEqual(set(run(P)['posterior']),set(HYPOTHESES))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            w=InventioWorld(Path(d)/'w.db'); g=w.init(100); a=w.run_inventio('main',g,P); b=w.run_inventio('main',a['head'],P); self.assertTrue(b['reused']); self.assertEqual(a['report'],b['report']); self.assertEqual(w.verify_inventio()['inventio_reports'],1)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=InventioWorld(Path(d)/'w.db'); g=w.init(5)
            with self.assertRaises(ValueError): w.run_inventio('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d); self.assertEqual(len(r['variants']),9); self.assertEqual(r['integrity']['inventio_reports'],9)
    def test_request(self): self.assertEqual(validate(json.loads((Path(__file__).resolve().parents[1]/'examples/lot34/request.json').read_text())),P)
