import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from math import log2
from observabilitas.engine import STATES,NAMES,TRUTH
from pertinentia.engine import subsets,partition,metrics,run as pertinentia
from parcimonia.engine import run as parcimonia,cost,frontier
from quorum_dynamica.engine import replay,EVENTS
from quorum_dynamica.campaign import DynamicsWorld,P,demo
from nidus_ferox.engine import sha

class TestPertinentia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=pertinentia()
    def test_subset_count(self):self.assertEqual(len(set(subsets())),256)
    def test_catalog_partition(self):
        for names in subsets():self.assertEqual(sum(partition(names).values()),162)
    def test_initial_entropy(self):self.assertAlmostEqual(self.r['initial_entropy_bits'],log2(162))
    def test_empty(self):self.assertEqual(metrics(())['signatures'],1)
    def test_duplicate(self):self.assertEqual(partition(('total',)).values().__len__(),partition(('total','total_copy')).values().__len__());self.assertEqual(metrics(('total',))['information_bits'],metrics(('total','total_copy'))['information_bits'])
    def test_duplicate_a(self):self.assertEqual(metrics(('a0',))['information_bits'],metrics(('a0','a0_copy'))['information_bits'])
    def test_chain_rule(self):
        for r in self.r['contexts']:self.assertAlmostEqual(r['information_bits']+r['remaining_bits'],log2(162))
    def test_nonnegative(self):
        for r in self.r['contexts']:
            for m in r['marginals']:self.assertGreaterEqual(m['gain_bits'],-1e-12)
    def test_full(self):self.assertEqual(metrics(NAMES)['signatures'],153);self.assertEqual(metrics(NAMES)['uniquely_identified_states'],144)
    def test_invalid(self):
        for names in [('bogus',),('a0','a0')]:
            with self.assertRaises(ValueError):partition(names)
    def test_temporal(self):self.assertAlmostEqual(metrics(('total','a0','a1'))['information_bits']-metrics(('total','a0'))['information_bits'],8/9)

class TestParcimonia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=parcimonia()
    def test_rows(self):self.assertEqual(len(self.r['subsets']),256)
    def test_min_cost(self):self.assertEqual(self.r['minimum_gradient_cost'],4);self.assertEqual(len(self.r['minimum_gradient_sets']),3)
    def test_max_signatures(self):self.assertEqual(self.r['maximum_signatures'],153);self.assertEqual(self.r['minimum_max_signatures_cost'],5)
    def test_uniform(self):self.assertTrue(all(r['uniform_candidates']>=2 for r in self.r['subsets']))
    def test_frontier(self):self.assertEqual({(r['cost'],r['signatures']) for r in self.r['frontier']},{(0,1),(1,9),(2,81),(4,149),(5,153)})
    def test_full_cost(self):self.assertEqual(cost(NAMES),15)
    def test_frontier_strict(self):self.assertEqual(frontier([{'cost':1,'signatures':2},{'cost':2,'signatures':2}]),[{'cost':1,'signatures':2}])

class TestDynamics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.h=replay()
    def test_counts(self):self.assertEqual([x['evaluation']['count'] for x in self.h],[14,14,2,1,1,0,1,1,2,2,1])
    def test_truth(self):self.assertEqual([x['evaluation']['truth_retained'] for x in self.h],[True]*4+[False,False]+[True]*5)
    def test_chain(self):
        prev=None
        for x in self.h:
            self.assertEqual(x['previous'],prev);self.assertEqual(x['id'],sha({k:v for k,v in x.items() if k!='id'}));prev=x['id']
    def test_repeat(self):self.assertEqual(self.h,replay())
    def test_bad_remove(self):
        with self.assertRaises(ValueError):replay([('remove','total',None,None)])
    def test_bad_revision(self):
        with self.assertRaises(ValueError):replay([('revise','total',F(1),F(0))])
    def test_bad_duplicate(self):
        with self.assertRaises(ValueError):replay([EVENTS[0],EVENTS[0]])
    def test_bad_error(self):
        with self.assertRaises(ValueError):replay([('add','total',F(1),F(-1))])
    def test_limit(self):
        with self.assertRaises(ValueError):replay([EVENTS[0]]*33)
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['campaign72_reports'],1);self.assertTrue(d['repeat']['reused']);self.assertEqual(d['receipt']['head'],d['repeat']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=DynamicsWorld(Path(d)/'db');g=w.init(2);w.run_dynamics('main',g,P)
            with self.assertRaises(ValueError):w.run_dynamics('main',g,P)
