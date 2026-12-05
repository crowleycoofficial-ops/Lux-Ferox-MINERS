import unittest
from fractions import Fraction as F
from geminus_digitalis import engine as g
from generalisatio import engine as gen
from deeptech_veritas import engine as ver
from deeptech_veritas.campaign import demo

class TestTwin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=g.fit();cls.report=gen.run();cls.rows=cls.report['cases']
    def test_partition(self):self.assertFalse(set(g.TRAIN)&set(g.HOLDOUT))
    def test_train_count(self):self.assertEqual(self.report['summary']['train']['cases'],6)
    def test_holdout_count(self):self.assertEqual(self.report['summary']['heldout']['cases'],12)
    def test_constant(self):self.assertEqual(self.c[0],1)
    def test_exact_coefficients(self):self.assertTrue(all(isinstance(x,F) for x in self.c))
    def test_fit_deterministic(self):self.assertEqual(self.c,g.fit())
    def test_train_pass(self):self.assertEqual(self.report['summary']['train']['qualified'],6)
    def test_holdout_pass(self):self.assertEqual(self.report['summary']['heldout']['qualified'],10)
    def test_energy(self):self.assertTrue(all(F(x['energy_residual_J'])==0 for x in self.rows))
    def test_uniform(self):self.assertTrue(all(x['max_error_K']==0 for x in self.rows if x['profile']=='uniform'))
    def test_range_failure(self):self.assertEqual(self.report['summary']['heldout']['range_violations'],1)
    def test_failure_retained(self):self.assertEqual(ver.run()['failure_count'],2)
    def test_fixed_geometry(self):
        with self.assertRaises(ValueError):g.geometry('unknown')
    def test_fixed_profile(self):
        with self.assertRaises(ValueError):g.initial(9,'unknown')
    def test_ref_maximum_principle(self):
        for name in g.TRAIN+g.HOLDOUT:
            n,e=g.geometry(name)
            for p in g.PROFILES:
                v=g.initial(n,p);y=g.reference(v,e);self.assertGreaterEqual(min(y),min(v));self.assertLessEqual(max(y),max(v));self.assertEqual(sum(v),sum(y))
    def test_ref_inherited_grid(self):
        from morphodynamica.engine import run
        old=run({'topology':'grid','profile':'gradient'})['history'][8];n,e=g.geometry('grid')
        self.assertEqual(g.reference(g.initial(n,'gradient'),e),tuple(F(int(x),int(old['denominator'])) for x in old['numerators']))
    def test_disconnected_means(self):
        n,e=g.geometry('three_rows');v=g.initial(n,'gradient');y=g.predict(v,e,self.c)
        for i in (0,3,6):self.assertEqual(sum(y[i:i+3]),sum(v[i:i+3]))
    def test_timing(self):
        t=ver.timing();self.assertEqual(len(t['samples']['reference']),7);self.assertLess(t['float_kernel_max_error_K']['surrogate'],1e-10)
    def test_demo(self):
        r=demo();self.assertEqual(r['integrity']['twin_replay'],'PASS');self.assertTrue(r['repeat']['reused']);self.assertEqual(r['receipt']['head'],r['repeat']['head'])
    def test_no_physical_claim(self):self.assertFalse(g.run()['live_twin']);self.assertFalse(ver.run()['physical_validation'])
