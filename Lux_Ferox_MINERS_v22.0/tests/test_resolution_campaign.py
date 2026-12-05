import unittest
from fractions import Fraction as F
from collections import Counter
from certitudo_numerica import engine as c
from spectralia import engine as s
from resolutio_multiscala import engine as r
from resolutio_multiscala.campaign import demo
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv

class TestResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.cert=c.run();cls.spec=s.run();cls.result=r.run();cls.diag=s.diagnostics()
    def test_catalogue(self):self.assertEqual(len(c.CATALOG),10);self.assertEqual(len(set(c.CATALOG)),10)
    def test_new(self):self.assertFalse(set(c.NEW)&set(inv.CATALOG))
    def test_count(self):self.assertEqual(len(self.cert['cases']),78)
    def test_residual(self):
        for m in c.RESOLUTIONS:self.assertEqual(c.residual(m)[:2],(0,0))
    def test_reference_residual(self):self.assertTrue(all(x==0 for x in c.residual(8)))
    def test_invalid_steps(self):
        with self.assertRaises(ValueError):c.residual(3)
    def test_degree(self):
        n,e=c.geometry('grid');v=g.initial(n,'gradient')
        with self.assertRaises(ValueError):c.solve(2,v,e)
    def test_certificate(self):
        for row in self.cert['cases']:
            self.assertTrue(all(F(row['error_exact'])**2<=F(b) for b in row['bound_squared'].values()))
    def test_reference(self):
        for name in c.CATALOG:
            n,e=c.geometry(name);v=g.initial(n,'gradient');self.assertEqual(c.solve(8,v,e),g.reference(v,e))
    def test_prefix(self):
        for name in c.CATALOG:
            n,e=c.geometry(name);v=g.initial(n,'alternating');l=g.lap(v,e);ll=g.lap(l,e)
            for m in c.RESOLUTIONS:
                if m>=inv.degree(n,e):self.assertEqual(c.solve(m,v,e,(l,ll)),c.solve(m,v,e))
    def test_spectral_moments(self):
        for row in self.spec['cases']:self.assertTrue(all(F(row[k])>=0 for k in ('moment1','moment2','moment4')))
    def test_uniform(self):self.assertTrue(all(F(row['moment4'])==0 and row['rayleigh'] is None for row in self.spec['cases'] if row['profile']=='uniform'))
    def test_reconstruct(self):self.assertLess(max(x['reconstruction_max_K'] for x in self.diag['cases']),1e-10)
    def test_parseval(self):self.assertLess(max(x['parseval_error_K2'] for x in self.diag['cases']),1e-9)
    def test_resolution_counts(self):self.assertEqual(Counter(x['steps'] for x in self.result['cases']),{2:8,4:8,8:14})
    def test_ops(self):self.assertEqual(self.result['applications'],160);self.assertEqual(self.result['reference_applications'],240)
    def test_prior(self):self.assertEqual(self.result['prior_applications'],126);self.assertEqual(self.result['prior_hybrid_applications'],140)
    def test_accuracy(self):self.assertTrue(all(x['error_K']<=.25 and x['error_K']<=x['bound_K']+1e-15 for x in self.result['cases']))
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['resolution_replay'],'PASS');self.assertTrue(d['repeat']['reused']);self.assertEqual(d['receipt']['head'],d['repeat']['head'])
