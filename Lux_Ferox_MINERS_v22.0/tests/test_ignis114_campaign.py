import unittest,json
from fractions import Fraction as F
from itertools import combinations
from heterodoxia import engine as h
from divergentia_cognitiva import engine as d
from ignis_scientificus import engine as i
from ignis_scientificus.campaign import demo
class TestIgnis114(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.h=h.run();cls.d=d.run();cls.i=i.run(cls.h,cls.d)
 def test_counts(self):self.assertEqual(self.h['counts'],{'4':19,'6':89})
 def test_exhaustive_four(self):
  e=tuple(combinations(range(4),2));self.assertEqual({h.canonical(4,s) for k in range(7) for s in combinations(e,k)},{c['edges'] for c in h.corpus(4)})
 def test_canonical(self):
  for n in (4,6):
   for c in h.corpus(n):self.assertEqual(h.canonical(n,c['edges']),c['edges'])
 def test_relabel(self):
  for n in (4,6):
   for c in h.corpus(n):self.assertEqual(h.canonical(n,tuple((n-1-a,n-1-b) for a,b in c['edges'])),c['edges'])
 def test_witness(self):
  for c in self.h['cases']:
   self.assertEqual(c['witness'] is None,c['commutes'])
   if c['witness']:
    j=c['witness']['basis'];self.assertEqual(c['witness']['defect'],[r[j] for r in c['defect']]);self.assertTrue(any(F(x) for x in c['witness']['defect']))
 def test_equitable(self):self.assertTrue(all(c['commutes']==c['cross_equitable'] for c in self.h['cases']))
 def test_refutations(self):self.assertEqual(self.h['hypotheses'],{'all_commute':93,'connected_sufficient':62,'regular_necessary':7,'cross_equitable_iff':0})
 def test_json_roundtrip(self):self.assertEqual(json.loads(json.dumps(self.h)),self.h)
 def test_panels(self):self.assertEqual(len(self.d['panels']),240)
 def test_equal_budget(self):
  for p in self.d['panels']:self.assertEqual(len(p['ids']),8);self.assertEqual(len(set(p['ids'])),8)
 def test_order_permutation(self):
  for n in (4,6):
   for p in d.PROFILES:self.assertEqual({c['id'] for c in d.order(n,p,0)},{c['id'] for c in h.corpus(n)})
 def test_invalid_profile(self):
  with self.assertRaises(ValueError):d.order(4,'unknown',0)
 def test_fixed_corpus(self):
  with self.assertRaises(ValueError):h.corpus(8)
 def test_replay(self):self.assertEqual(self.i,i.run(self.h,self.d))
 def test_mad(self):self.assertEqual([r['all_three_refuted'] for r in self.i['summary'] if r['profile']=='mad_scientist'],[24,24])
 def test_diversity(self):self.assertEqual([r['mean_strata'] for r in self.i['summary'] if r['profile']=='transversalis'],['8','8'])
 def test_residues(self):self.assertEqual(len(self.i['residues']),3)
 def test_demo(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['ignis114_replay'],'PASS')
