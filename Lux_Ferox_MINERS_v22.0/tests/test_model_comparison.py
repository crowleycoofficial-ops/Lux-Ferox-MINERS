import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from model_pluralis.engine import predict,energy,MODELS,run as plural
from divergentia.engine import discrepancy,window,run as diverge
from metamodelis.engine import expected_error,run as meta
from metamodelis.campaign import ModelWorld,P,demo,run
from synthesis.engine import CASES,PROFILES,STEPS

class TestPlural(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=plural()
    def test_count(self):self.assertEqual(len(self.r['experiments']),8)
    def test_horizon(self):self.assertTrue(all(len(e['history'])==25 for e in self.r['experiments']))
    def test_energies(self):
        for e in self.r['experiments']:
            for row in e['history']:
                for pair in row['excess_K'].values():self.assertEqual(energy(list(map(F,pair))),F(row['energy_J']))
    def test_uniform(self):
        for c in CASES:
            for t in range(STEPS+1):self.assertEqual(len({predict(m,c,'uniform',t) for m in MODELS}),1)
    def test_no_coupling(self):
        for c in ('isolated','ambient'):
            for t in range(STEPS+1):self.assertEqual(predict(MODELS[0],c,'gradient',t),predict('uncoupled',c,'gradient',t))
    def test_lumped_initial(self):self.assertEqual(predict('lumped','coupled','gradient',0),(F(8),F(8)))
    def test_reference_initial(self):self.assertEqual(predict(MODELS[0],'coupled','gradient',0),(F(20),F(0)))
    def test_invalid(self):
        for args in [('x','coupled','gradient',0),('lumped','x','gradient',0),('lumped','coupled','x',0),('lumped','coupled','gradient',True),('lumped','coupled','gradient',25)]:
            with self.assertRaises(ValueError):predict(*args)

class TestDivergence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=diverge();cls.rows={(r['case'],r['profile'],r['model']):r for r in cls.r['comparisons']}
    def test_count(self):self.assertEqual(len(self.rows),16)
    def test_discrepancy(self):self.assertEqual(discrepancy(['20','0'],['8','8']),12)
    def test_window(self):self.assertEqual(window([F(0),F(2),F(0)],F(1))['persistent_from_within_horizon'],2)
    def test_window_empty(self):self.assertIsNone(window([F(2)],F(1))['persistent_from_within_horizon'])
    def test_window_all(self):self.assertEqual(window([F(0)],F(1))['persistent_from_within_horizon'],0)
    def test_coupled(self):self.assertEqual(self.rows['coupled','gradient','lumped']['tolerances']['1/10']['persistent_from_within_horizon'],21)
    def test_composite(self):self.assertEqual(self.rows['composite','gradient','lumped']['tolerances']['1/10']['persistent_from_within_horizon'],12)
    def test_ambient(self):self.assertIsNone(self.rows['ambient','gradient','lumped']['tolerances']['1/10']['persistent_from_within_horizon'])
    def test_transient(self):
        r=self.rows['composite','gradient','uncoupled'];self.assertEqual(r['max_error_step'],4);self.assertGreater(F(r['max_error_K']),4);self.assertLess(F(r['final_error_K']),1);self.assertEqual(r['tolerances']['1']['first_qualified'],0);self.assertEqual(r['tolerances']['1']['persistent_from_within_horizon'],19)
    def test_all_initial_lumped(self):
        for c in CASES:self.assertEqual(F(self.rows[c,'gradient','lumped']['max_error_K']),12)

class TestMeta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=meta()
    def test_checks(self):self.assertEqual(self.r['checks'],400)
    def test_uniform(self):
        for c in CASES:
            for m in MODELS[1:]:self.assertEqual(expected_error(m,c,'uniform',17),0)
    def test_monotonic(self):
        for c in CASES:
            vals=[expected_error('lumped',c,'gradient',t) for t in range(100)];self.assertEqual(vals,sorted(vals,reverse=True))
    def test_future(self):
        for r in self.r['relations']:
            t=r['all_future_from_0_1K']
            if t is not None:
                for i in range(t,100):self.assertLessEqual(expected_error(r['model'],r['case'],r['profile'],i),F(1,10))
    def test_no_uncoupled_certificate(self):self.assertTrue(all(r['all_future_from_0_1K'] is None for r in self.r['relations'] if r['model']=='uncoupled'))
    def test_bad_model(self):
        with self.assertRaises(ValueError):expected_error('x','coupled','gradient',0)
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['campaign75_reports'],1);self.assertTrue(d['repeat']['reused']);self.assertEqual(d['receipt']['head'],d['repeat']['head']);self.assertEqual(d['report'],run())
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=ModelWorld(Path(d)/'db');g=w.init(2);w.run_models('main',g,P)
            with self.assertRaises(ValueError):w.run_models('main',g,P)
    def test_bad_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=ModelWorld(Path(d)/'db');g=w.init(2)
            with self.assertRaises(ValueError):w.run_models('main',g,{'suite':'bad'})
