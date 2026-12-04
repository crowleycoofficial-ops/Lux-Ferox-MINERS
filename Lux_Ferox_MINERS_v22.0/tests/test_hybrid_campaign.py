import unittest
from fractions import Fraction as F
from math import comb
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from extrapolatio import engine as ex
from surrogatus_hybridus import engine as hy
from surrogatus_hybridus.campaign import demo

class TestHybrid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.i=inv.run();cls.e=ex.run();cls.h=hy.run();cls.rows=cls.h['cases']
    def test_count(self):self.assertEqual(len(self.rows),24)
    def test_new(self):self.assertEqual(self.h['summary']['new']['cases'],6)
    def test_no_training_overlap(self):self.assertFalse(set(inv.NEW)&set(g.TRAIN+g.HOLDOUT))
    def test_invariants(self):self.assertTrue(self.i['all_constrained_invariants'])
    def test_legacy_failure(self):self.assertGreater(self.i['legacy_violation_cases'],0)
    def test_degree(self):self.assertTrue(all(inv.degree(*inv.geometry(n))<=4 for n in inv.CATALOG))
    def test_degree_reject(self):
        with self.assertRaises(ValueError):inv.constrained((F(1),)*6,[(0,i) for i in range(1,6)])
    def test_geometry_reject(self):
        with self.assertRaises(ValueError):inv.geometry('unknown')
    def test_component_count(self):self.assertEqual(len(inv.components(*inv.geometry('three_rows'))),3)
    def test_bernstein_identity(self):
        p=(F(2),F(-3),F(4));a,b=F(1),F(3);beta=ex.bernstein(p,a,b)
        for t in (F(0),F(1,3),F(1)):
            self.assertEqual(ex.evaluate(p,a+(b-a)*t),sum(x*comb(2,k)*t**k*(1-t)**(2-k) for k,x in enumerate(beta)))
    def test_residual_zero(self):self.assertEqual(ex.evaluate(ex.residual(g.fit()),F(0)),0)
    def test_bounds_sample(self):
        for r in self.e['enclosures']:
            p=ex.residual(g.fit());hi=r['interval'][1];u=F(r['upper_exact'])
            self.assertTrue(all(abs(ex.evaluate(p,F(i*hi,101)))<=u for i in range(102)))
    def test_extrapolation(self):self.assertGreater(self.e['enclosures'][-1]['upper'],100*self.e['enclosures'][1]['upper'])
    def test_invalid_spectral(self):
        with self.assertRaises(ValueError):ex.enclosure(g.fit(),9)
    def test_hybrid_qualified(self):self.assertEqual(self.h['summary']['all']['hybrid']['qualified'],24)
    def test_constrained_failure(self):self.assertEqual(self.h['summary']['all']['constrained']['qualified'],23)
    def test_bound(self):self.assertTrue(all(r['constrained_error_K']<=r['bound_K'] for r in self.rows))
    def test_ops(self):self.assertEqual(self.h['summary']['all']['hybrid_applications'],140)
    def test_reuse_prefix(self):
        for r in self.rows:
            n,e=inv.geometry(r['geometry']);v=g.initial(n,r['profile']);y,b,m,ops=hy.hybrid(r['geometry'],r['profile'])
            self.assertEqual(y,inv.constrained(v,e) if m=='constrained' else g.reference(v,e));self.assertEqual(ops,4 if m=='constrained' else 8)
    def test_uniform(self):self.assertTrue(all(r['mode']=='constrained' and r['hybrid_error_K']==0 for r in self.rows if r['profile']=='uniform'))
    def test_conservatism(self):self.assertEqual(len(self.h['residues'][1]['cases']),10)
    def test_no_physical(self):self.assertFalse(self.h['physical_validation'])
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['hybrid_replay'],'PASS');self.assertTrue(d['repeat']['reused']);self.assertEqual(d['receipt']['head'],d['repeat']['head'])
