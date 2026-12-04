import unittest,tempfile
from pathlib import Path
from itertools import combinations
import numpy as np
from convergentia import engine as c
from affordantia import engine as a
from cognitio_geometrica import engine as g
from cognitio_geometrica.campaign import run,GeometryWorld,P,demo
from rupestris_vision.engine import template

class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.report=run()
    def test_six_areas(self):self.assertEqual(len(c.run()['rows']),6)
    def test_square(self):self.assertEqual(c.solve(36)['shape'],[6,6])
    def test_nonsquare(self):self.assertEqual(c.solve(72)['shape'],[8,9])
    def test_area_invariant(self):
        for r in c.run()['rows']:self.assertEqual(np.prod(r['shape']),r['area'])
    def test_perimeter(self):
        for r in c.run()['rows']:self.assertEqual(2*sum(r['shape']),r['perimeter'])
    def test_direct_agreement(self):self.assertTrue(all(r['agree'] for r in c.run()['rows']))
    def test_invalid_area(self):
        for x in (True,36.,0,37):
            with self.assertRaises(ValueError):c.solve(x)
    def test_support_count(self):self.assertEqual(len(a.run()['rows']),18)
    def test_support_totals(self):self.assertEqual((a.run()['feasible'],a.run()['changed'],a.run()['infeasible']),(14,7,4))
    def test_support_rotation(self):self.assertEqual(a.fit(36,(4,24))['shape'],[4,9])
    def test_infeasible(self):self.assertIsNone(a.fit(48,(3,12))['shape'])
    def test_fit_invariants(self):
        for r in a.run()['rows']:
            if r['shape']:
                w,h=r['shape'];x,y=r['support'];self.assertEqual(w*h,r['area']);self.assertTrue((w<=x and h<=y) or (h<=x and w<=y));self.assertGreaterEqual(r['perimeter'],c.solve(r['area'])['perimeter'])
    def test_invalid_support(self):
        with self.assertRaises(ValueError):a.fit(36,(99,99))
    def test_rotation(self):self.assertEqual(g.canonical(g.A),g.canonical(tuple((x+3)%12 for x in g.A)))
    def test_reflection(self):self.assertEqual(g.canonical(g.A),g.canonical(tuple(-x%12 for x in g.A)))
    def test_homometry(self):self.assertEqual(g.autocorrelation(g.A),g.autocorrelation(g.B))
    def test_noncongruence(self):self.assertNotEqual(g.canonical(g.A),g.canonical(g.B))
    def test_autocorr_invariants(self):
        for p in combinations(range(12),4):
            r=g.autocorrelation(p);self.assertEqual(r[0],4);self.assertEqual(sum(r),16);self.assertEqual(r[1:],r[:0:-1])
    def test_invalid_points(self):
        for p in ((0,0,1,2),(0,1,2,12),(0,1,2,True)):
            with self.assertRaises(ValueError):g.canonical(p)
    def test_image_invariance(self):
        for n in ('ring','cross','stripes'):
            m=template(n);self.assertEqual(g.image_signature(m),g.image_signature(np.rot90(np.fliplr(m))))
    def test_image_distinct(self):self.assertEqual(g.run()['distinct_image_signatures'],3)
    def test_exhaustive_partition(self):
        r=g.run()['exhaustive'];self.assertEqual(r['subsets'],495);self.assertEqual(r['dihedral_classes']-r['autocorrelation_classes'],sum(len(x)-1 for x in r['ambiguous_groups']))
    def test_invalid_image(self):
        with self.assertRaises(ValueError):g.image_signature(np.zeros((48,48),dtype=np.uint8))
    def test_reproducible(self):self.assertEqual(self.report,run())
    def test_scope(self):self.assertFalse(self.report['historical_validation']);self.assertFalse(self.report['cognitio_geometrica']['neural_validation'])
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['campaign60_replay'],'PASS');self.assertTrue(d['repeat']['reused']);self.assertEqual(d['repeat']['cost_units'],0)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=GeometryWorld(Path(d)/'db');head=w.init(2);w.run_geometry('main',head,P)
            with self.assertRaises(ValueError):w.run_geometry('main',head,P)
    def test_invalid_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=GeometryWorld(Path(d)/'db');head=w.init(2)
            with self.assertRaises(ValueError):w.run_geometry('main',head,{})
