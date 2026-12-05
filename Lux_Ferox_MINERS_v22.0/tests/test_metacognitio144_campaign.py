import unittest,json
from fractions import Fraction as F
from ego_scientificum.engine import PATHS,REGIMES
from memoria_adaptiva.engine import trace,update,RULES,SCENARIOS,scenario_weights
from memoria_adaptiva.campaign import run
class Meta144Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run()
 def test_update(self):self.assertEqual(update(F(1,2),1),(F(3,4),F(1,2)))
 def test_invalid(self):
  with self.assertRaises(ValueError):trace((2,),'MIXTURE')
 def test_no_future(self):
  for r in RULES:self.assertEqual(trace((1,)*8,r)[:4],trace((1,)*4+(0,)*4,r)[:4])
 def test_mirror(self):
  for r in RULES:
   for b in PATHS:self.assertEqual(trace(b,r),tuple((1-p,1-q) for p,q in trace(tuple(1-v for v in b),r)))
 def test_weights(self):self.assertTrue(all(sum(scenario_weights(z,r))==1 for z,r in SCENARIOS.values()))
 def test_memoryless(self):self.assertTrue(all(p==F(1,2) for p,q in trace((1,)*8,'MEMORYLESS')))
 def test_window(self):self.assertEqual(trace((0,0,1,1),'WINDOW2')[-1],trace((1,1),'WINDOW2')[-1])
 def test_mix_initial(self):self.assertEqual(trace((1,),'MIXTURE'),trace((1,),'STATIC'))
 def test_stable_calibration(self):self.assertEqual(F(self.r['calibratio']['groups']['stable']['STATIC']['exact_probability_gap']),0)
 def test_bins(self):
  for group in self.r['calibratio']['groups'].values():
   for row in group.values():self.assertEqual(sum(F(b['mass']) for b in row['bins']),1)
 def test_gap(self):
  for group in self.r['calibratio']['groups'].values():
   for row in group.values():self.assertLessEqual(F(row['ece10']),F(row['exact_probability_gap']))
 def test_confusion(self):
  for row in self.r['deviatio']['confusion'].values():self.assertEqual(sum(map(F,row.values())),1)
 def test_overlap(self):self.assertEqual(self.r['deviatio']['overlap_paths'],256)
 def test_threshold(self):
  d=self.r['deviatio']['likelihood_ratio_thresholds']
  for k in d['1']:self.assertGreaterEqual(F(d['1'][k]),F(d['2'][k]));self.assertGreaterEqual(F(d['2'][k]),F(d['4'][k]))
 def test_metrics(self):
  for row in self.r['memoria_adaptiva']['rows'].values():
   for m in row.values():self.assertTrue(all(0<=F(v)<=1 for v in m.values()))
 def test_uninformative(self):
  for row in self.r['memoria_adaptiva']['summary']['uninformative'].values():self.assertEqual(F(row['accuracy']),F(1,2))
 def test_mixture_bruteforce(self):
  from itertools import product
  from memoria_adaptiva.engine import H
  for bits in [(0,)*8,(1,)*8,(0,1)*4,(0,)*4+(1,)*4]:
   numerator=denominator=F(0)
   for h in H:
    for z in product((0,1),repeat=8):
     w=F(1,6)
     for a,b in zip(z,z[1:]):w*=h if a!=b else 1-h
     for a,b in zip(z,bits):w*=F(3,4) if a==b else F(1,4)
     denominator+=w;numerator+=w*z[-1]
   self.assertEqual(trace(bits,"MIXTURE")[-1][1],numerator/denominator)
 def test_serial(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_copy(self):r=run();r.clear();self.assertIn('schema',run())
