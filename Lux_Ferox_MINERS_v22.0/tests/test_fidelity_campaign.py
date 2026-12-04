import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from synthesis.engine import CASES,PROFILES,STEPS
from fidelitas.engine import history,restrict,lift,error,run as fid
from transitio.engine import switch,run as tr,TOLS
from oeconomia_computationalis.engine import kernel,run as econ,METHODS
from oeconomia_computationalis.campaign import FidelityWorld,demo,P,run

class TestFidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=fid()
    def test_count(self):self.assertEqual(len(self.report['comparisons']),8)
    def test_exact_checks(self):self.assertEqual(self.report['exact_state_checks'],200)
    def test_basis(self):
        for c in CASES:
            for p in PROFILES:self.assertEqual(history(c,p,'local'),history(c,p,'modal'))
    def test_mean(self):
        for c in CASES:
            for p in PROFILES:self.assertEqual(list(map(restrict,history(c,p,'local'))),list(map(restrict,history(c,p,'mean'))))
    def test_roundtrip(self):self.assertEqual(lift(F(8),F(20)),(F(20),F(0)))
    def test_projection(self):self.assertEqual(restrict((F(20),F(0))),restrict((F(8),F(8))))
    def test_local_loss(self):self.assertEqual(error((F(20),F(0)),lift(F(8))),12)
    def test_invalid(self):
        with self.assertRaises(ValueError):history('bad','uniform','local')
    def test_uniform(self):
        for c in CASES:self.assertEqual(history(c,'uniform','local'),history(c,'uniform','mean'))

class TestTransition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=tr()
    def test_count(self):self.assertEqual(len(self.r['experiments']),16)
    def test_bound(self):
        for r in self.r['experiments']:self.assertLessEqual(F(r['max_error_K']),F(r['tolerance_K']))
    def test_isolated(self):self.assertIsNone(switch('isolated','gradient',F(1))['switch_step'])
    def test_coupled(self):self.assertEqual(switch('coupled','gradient',F(1))['switch_step'],11)
    def test_composite(self):self.assertEqual(switch('composite','gradient',F(1,10))['switch_step'],12)
    def test_uniform(self):
        for c in CASES:
            for t in TOLS:self.assertEqual(switch(c,'uniform',t)['switch_step'],0)
    def test_invalid(self):
        with self.assertRaises(ValueError):switch('coupled','gradient',F(2))
    def test_mean_only_count(self):self.assertEqual(switch('composite','gradient',F(1))['mean_only_transitions'],17)
    def test_exact_before_switch(self):
        r=switch('composite','gradient',F(1));self.assertEqual([tuple(map(F,p)) for p in r['history'][:7]],history('composite','gradient','local')[:7])

class TestEconomy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=econ()
    def test_count(self):self.assertEqual(len(self.r['comparisons']),5)
    def test_output(self):self.assertTrue(all(r['output_pairs']==200 for r in self.r['comparisons']))
    def test_implementation(self):self.assertTrue(all(r['max_implementation_error_K']<1e-12 for r in self.r['comparisons']))
    def test_energy(self):self.assertTrue(all(r['max_energy_error_J']<1e-12 for r in self.r['comparisons']))
    def test_timing_excluded(self):self.assertNotIn('timing',self.r)
    def test_invalid(self):
        with self.assertRaises(ValueError):kernel('bad',0,0,20,0)
    def test_replay(self):
        d=demo();self.assertEqual(d['integrity']['campaign78_reports'],1);self.assertEqual(d['report'],run());self.assertTrue(d['repeat']['reused']);self.assertEqual(d['receipt']['head'],d['repeat']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=FidelityWorld(Path(d)/'db');g=w.init(2);w.run_fidelity('main',g,P)
            with self.assertRaises(ValueError):w.run_fidelity('main',g,P)
    def test_invalid_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=FidelityWorld(Path(d)/'db');g=w.init(2)
            with self.assertRaises(ValueError):w.run_fidelity('main',g,{})
