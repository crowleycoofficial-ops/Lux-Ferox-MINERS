import unittest, tempfile, math
from pathlib import Path
from fractions import Fraction as F
from substrata.engine import run as registry,probe
from computatio_heterogenea import engine as h
from frugalitas_physica import engine as e
from frugalitas_physica.campaign import demo,SubstrateWorld
from compilatio_scientifica.engine import power

class SubstrateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=h.run();cls.rows={r['method']:r for r in cls.report['results']}
    def test_catalog_distinct(self):self.assertEqual(len({r['id'] for r in registry()['catalog']}),9)
    def test_photonic_unavailable(self):self.assertEqual(next(r['status'] for r in registry()['catalog'] if r['id']=='photonic'),'not_tested')
    def test_storage_not_compute(self):self.assertEqual(next(r['family'] for r in registry()['catalog'] if r['id']=='dna_storage'),'storage_only')
    def test_probe_no_energy_claim(self):self.assertEqual(probe()['energy_measurement'],'NOT_MEASURED')
    def test_output_count(self):self.assertTrue(all(len(r['outputs'])==18 for r in self.rows.values()))
    def test_exact_reference(self):
        for r in self.rows.values():self.assertEqual(tuple(F(o['exact_reference']) for o in r['outputs']),power())
    def test_scalar64(self):self.assertLess(self.rows['scalar64']['max_normalized_error'],1e-14)
    def test_numpy64(self):self.assertLess(self.rows['numpy64']['max_normalized_error'],1e-14)
    def test_numpy32(self):self.assertLess(self.rows['numpy32']['max_normalized_error'],1e-6)
    def test_fixed8_rejected_some(self):self.assertEqual(self.rows['fixed8']['qualified_outputs'],3)
    def test_fixed16_qualified(self):self.assertEqual(self.rows['fixed16']['qualified_outputs'],18)
    def test_fixed16_better(self):self.assertLess(self.rows['fixed16']['max_normalized_error'],self.rows['fixed8']['max_normalized_error'])
    def test_unknown_backend(self):
        with self.assertRaises(ValueError):h.evaluate('gpu')
    def test_fixed_arithmetic(self):self.assertTrue(all(isinstance(x,F) for x in h.evaluate('fixed16')))
    def test_exact_units(self):
        for r in self.rows.values():
            for i,(m,n,d) in enumerate(h.REQUESTS):self.assertEqual(r['outputs'][i]['unit'],h.DOMAINS[d][2]);self.assertEqual(F(r['outputs'][i]['time_s']),n*h.H*h.DOMAINS[d][1])
    def test_energy_units(self):self.assertEqual(e.scenario(1000,18)[1]['illustrative_batch_mJ'],20)
    def test_energy_per_valid(self):self.assertEqual(e.scenario(1000,4)[1]['illustrative_mJ_per_qualified_output'],5)
    def test_zero_qualified(self):self.assertIsNone(e.scenario(1000,0)[0]['illustrative_mJ_per_qualified_output'])
    def test_bad_energy_inputs(self):
        for t,n in [(-1,18),(math.nan,18),(1,19),(True,1),(1,True)]:
            with self.assertRaises(ValueError):e.scenario(t,n)
    def test_no_energy_measure(self):self.assertFalse(e.run()['energy_measured'])
    def test_replay(self):
        r=demo();self.assertEqual(r['integrity']['substrate_reports'],1);self.assertEqual(r['integrity']['substrate_replay'],'PASS');self.assertTrue(r['repeat']['reused']);self.assertEqual(r['repeat']['head'],r['receipt']['head'])
    def test_missing_prior(self):
        with tempfile.TemporaryDirectory() as d:
            w=SubstrateWorld(Path(d)/'world.db');g=w.init(10)
            with self.assertRaises(ValueError):w.run_substrates('main',g)
