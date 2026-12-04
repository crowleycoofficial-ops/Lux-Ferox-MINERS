import unittest
from fractions import Fraction as F
from canonica import engine as c
from translatio_scientifica import engine as t
from invariantia_universalis import engine as i
from invariantia_universalis.campaign import demo

class TestUniversitas108(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=c.run();cls.t=t.run();cls.i=i.run()
    def test_count(self):self.assertEqual(self.c['canonical_count'],42)
    def test_map(self):
        for n,p in c.CASES:
            self.assertEqual(len({str(c.canonical(c.specimen(n,p,d))) for d in c.DOMAINS}),1)
    def test_step(self):self.assertTrue(all(r['canonical']['step']=='1/8' for r in self.c['cases']))
    def test_controls(self):self.assertEqual(self.c['negative_controls'],dict.fromkeys(('step','topology','initial','forcing'),True))
    def test_invalid_permutation(self):
        s=c.specimen('ring_8','uniform','thermal')
        with self.assertRaises(ValueError):c.canonical({**s,'p':(0,)*8})
    def test_invalid_scale(self):
        s=c.specimen('ring_8','uniform','thermal')
        with self.assertRaises(ValueError):c.canonical({**s,'scale':F(0)})
    def test_invalid_forcing(self):
        s=c.specimen('ring_8','uniform','thermal')
        with self.assertRaises(ValueError):c.canonical({**s,'forcing':F(1)})
    def test_invalid_domain(self):
        with self.assertRaises(ValueError):c.specimen('ring_8','uniform','other')
    def test_invalid_case(self):
        with self.assertRaises(ValueError):c.specimen('ring_8','unknown','thermal')
    def test_restore(self):
        for n,p in c.CASES:
            for d in c.DOMAINS:
                s=c.specimen(n,p,d);self.assertEqual(c.restore(s,tuple(map(F,c.canonical(s)['initial']))),s['x'])
    def test_exact(self):self.assertEqual(self.t['exact'],126)
    def test_cost(self):self.assertEqual((self.t['shared_solves'],self.t['separate_solves'],self.t['canonical_laplacian_applications'],self.t['separate_physical_edge_sweeps']),(42,126,133,1008))
    def test_conservation(self):self.assertEqual(self.i['conservation_pass'],126)
    def test_nonincrease(self):self.assertEqual(self.i['nonincrease_pass'],126)
    def test_strict_decrease(self):self.assertEqual(self.i['strict_decrease_by_domain'],dict.fromkeys(c.DOMAINS,30))
    def test_invariants(self):self.assertTrue(all(r['five_invariants'] for r in self.i['cases']))
    def test_units(self):self.assertEqual({r['conserved_unit'] for r in self.i['cases']},{'J','C','kg m/s'})
    def test_thermal_quadratic(self):self.assertTrue(all(r['quadratic_unit']=='J K' for r in self.i['cases'] if r['domain']=='thermal'))
    def test_no_physical_validation(self):self.assertFalse(any(r['physical_validation'] for r in (self.c,self.t,self.i)))
    def test_demo(self):
        r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['universitas108_replay'],'PASS')
