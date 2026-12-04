import unittest
from fractions import Fraction as F
from corpus_scientificum import engine as c
from nexus_epistemicus import engine as n
from emergentia_scientifica import engine as e
from experimentum_crucis import engine as exp
from geminus_digitalis import engine as g
from emergentia_scientifica.campaign import demo
class TestSynthesis102(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c=c.run();cls.n=n.run();cls.e=e.run()
    def test_inventory(self):self.assertEqual((self.c['benchmark_count'],self.c['campaign_count']),(99,18))
    def test_unique(self):self.assertEqual(self.c['distinct_contents'],117)
    def test_query(self):self.assertTrue(c.query(self.c,'THEOREMATA'))
    def test_query_empty(self):
        with self.assertRaises(ValueError):c.query(self.c,' ')
    def test_query_absent(self):self.assertEqual(c.query(self.c,'zzzzzzzzzzzzzz'),[])
    def test_metadata_scope(self):self.assertFalse(self.c['semantic_index'])
    def test_graph(self):self.assertTrue(n.validate(self.n['nodes'],self.n['edges']))
    def test_witnesses(self):self.assertEqual(sum(x['relation']=='REFUTES' for x in self.n['edges']),3)
    def test_bad_edge(self):
        with self.assertRaises(ValueError):n.validate(self.n['nodes'],[{'from':'missing','to':'H1','relation':'REFUTES'}])
    def test_cycle(self):
        with self.assertRaises(ValueError):n.validate(self.n['nodes'],self.n['edges']+[{'from':'D-102','to':'TH-02','relation':'PREMISE_FOR'}])
    def test_methods(self):self.assertEqual(self.e['methods'],{'telescopic':19,'exact_mode':17})
    def test_exact(self):self.assertTrue(all(F(x['error_exact'])==0 for x in self.e['cases'] if x['method']=='exact_mode'))
    def test_bound(self):self.assertTrue(all(F(x['error_exact'])<=F(x['bound_exact'])<=F(1,4) for x in self.e['cases']))
    def test_invariants(self):self.assertTrue(all(x['invariants'] for x in self.e['cases']))
    def test_ops(self):self.assertEqual((self.e['applications'],self.e['prior_applications'],self.e['reference_applications']),(145,190,288))
    def test_negative_mode(self):
        k,links=exp.geometry('path');v=g.initial(k,'gradient');self.assertIsNone(e.mode(v,links,g.lap(v,links)))
    def test_zero_mode(self):
        k,links=exp.geometry('grid');v=g.initial(k,'uniform');self.assertEqual(e.mode(v,links,g.lap(v,links)),(v,['0']))
    def test_component_mode(self):
        k,links=exp.geometry('three_rows');v=g.initial(k,'alternating');self.assertEqual(e.mode(v,links,g.lap(v,links))[0],g.reference(v,links))
    def test_no_physical(self):self.assertFalse(self.e['physical_validation'])
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['synthesis102_replay'],'PASS');self.assertTrue(d['repeat']['reused'])
