import unittest
from fractions import Fraction as F
from combinatoria_scientifica import engine as c
from transformatio import engine as t
from demonstratio import engine as d
from demonstratio.campaign import demo
from geminus_digitalis import engine as g

class TestComposita105(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=d.run()
    def test_corpus(self):self.assertEqual((len(c.HISTORICAL),len(c.NEW),len(set(c.CASES))),(36,6,42))
    def test_fixed(self):
        with self.assertRaises(ValueError):c.specimen('arbitrary','uniform')
    def test_center(self):
        for n,p in c.CASES:
            v,e=c.specimen(n,p);mu,w=c.center(v,e);self.assertEqual(tuple(a+b for a,b in zip(mu,w)),v);self.assertEqual(g.lap(mu,e),(F(0),)*len(v))
    def test_relation(self):self.assertEqual(c.relation(((1,0),(0,1)),(2,3)),(2,3))
    def test_inconsistent(self):self.assertIsNone(c.relation(((1,0,0),(0,1,0)),(2,3,1)))
    def test_dependent(self):self.assertIsNone(c.relation(((1,2),(2,4)),(3,6)))
    def test_invalid_dimension(self):
        with self.assertRaises(ValueError):c.relation((),(1,))
    def test_exact(self):self.assertEqual(self.r['exact'],42)
    def test_methods(self):self.assertEqual(self.r['methods'],{'reference_prefix':10,'component_mode':17,'krylov':15})
    def test_certificates(self):self.assertEqual(sum(r['certificate'] is True for r in self.r['cases']),15)
    def test_invariants(self):self.assertTrue(all(r['invariants'] for r in self.r['cases']))
    def test_cost(self):self.assertEqual((self.r['applications'],self.r['historical_applications'],self.r['prior_applications'],self.r['reference_applications']),(133,96,145,336))
    def test_remainder(self):
        for a in ((F(-2),F(3)),(F(6),F(-11),F(6))):self.assertEqual(t.remainder(a),d.independent_remainder(a))
    def test_rational(self):self.assertTrue(all(isinstance(x,F) for x in t.remainder((F(1),F(2)))))
    def test_invalid_rank(self):
        with self.assertRaises(ValueError):t.remainder((F(1),))
    def test_tamper(self):
        x=c.discover('grid','alternating');self.assertTrue(d.verify_relation(x));x['relation']=(x['relation'][0]+1,*x['relation'][1:]);self.assertFalse(d.verify_relation(x))
    def test_fallback(self):
        x=c.discover('path','gradient');self.assertEqual(x['kind'],'reference_prefix');self.assertEqual(t.reconstruct(x)[:2],(g.reference(x['v'],x['e']),8))
    def test_new(self):self.assertEqual(sum(r['partition']=='new' and r['exact'] for r in self.r['cases']),6)
    def test_scope(self):self.assertFalse(self.r['physical_validation'])
    def test_demo(self):
        r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['composita105_replay'],'PASS')
