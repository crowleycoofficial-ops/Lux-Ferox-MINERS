import unittest
from fractions import Fraction as F
from morphismus import engine as m
from dualitas import engine as d
from commutativitas import engine as c
from oxygena_scientifica import engine as o
from commutativitas.campaign import demo
class TestMorphismus111(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.m=m.run();cls.d=d.run();cls.c=c.run();cls.o=o.run()
 def test_counts(self):self.assertEqual((self.m['exact_maps'],self.m['noncommuting_maps']),(10,2))
 def test_left_inverse(self):
  for g,p in m.CASES:
   _,_,s,q,_,_=m.operators(g,p);self.assertEqual(m.mm(q,s),m.eye(2))
 def test_coarse_stochastic(self):
  for g,p in m.CASES:
   *_,b=m.operators(g,p);self.assertTrue(all(sum(r)==1 and min(r)>=0 for r in b))
 def test_path_failure(self):self.assertFalse(m.inspect('path','adjacent')['commutes'])
 def test_cycle(self):self.assertTrue(m.inspect('cycle','adjacent')['commutes'])
 def test_witness(self):
  for r in self.m['cases']:
   if not r['commutes']:self.assertTrue(any(F(x) for x in r['witness']['defect']))
 def test_lift(self):
  for g,p in m.CASES:
   _,_,s,q,a,b=m.operators(g,p);self.assertEqual(m.mm(a,s)==m.mm(s,b),m.inspect(g,p)['commutes'])
 def test_duality(self):self.assertEqual(self.d['exact_checks'],48)
 def test_circulation(self):self.assertEqual(self.d['cycle_counterexample']['circulation'],'4')
 def test_trajectory_count(self):self.assertEqual(self.c['trajectory_checks'],96)
 def test_disagreements(self):self.assertEqual(self.c['nonzero_checks'],11)
 def test_accidental(self):self.assertEqual(self.c['accidental_agreements'],2)
 def test_certified(self):self.assertTrue(all(F(e)==0 for r in self.c['cases'] if r['commutes'] for e in r['errors']))
 def test_residues(self):self.assertEqual(len(self.c['residues']),4)
 def test_panels(self):self.assertEqual([r['checks'] for r in self.o['profiles']],[4]*4)
 def test_panels_counterexamples(self):self.assertEqual([r['counterexamples'] for r in self.o['profiles']],[0,2,1,1])
 def test_demo(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['morphismus111_replay'],'PASS')
