import unittest
from observabilitas_systemica.engine import STATES,PROFILES,measure,candidates,run
from diagnostica_systemica.engine import diagnose,faults
from adaptatio_systemica.engine import choose,MODES,run as adaptive
class AdaptatioTests(unittest.TestCase):
 def test_counts(self): self.assertEqual(len(STATES),24);self.assertEqual(len(adaptive()['rows']),384)
 def test_truth_retained(self):
  for s in STATES:
   for p in PROFILES:self.assertIn(s,candidates({k:measure(s)[k] for k in p}))
 def test_refinement(self):
  for s in STATES:
   y=measure(s);self.assertLessEqual(len(candidates(y)),len(candidates({'total':y['total']})))
 def test_supply_ambiguity(self):self.assertEqual(len(candidates({'total':0,'a':0,'b':0,'supply':0})),4)
 def test_inconsistent(self):self.assertEqual(diagnose({'total':999})['status'],'inconsistent')
 def test_unknown_channel(self):
  with self.assertRaises(ValueError):candidates({'bad':0})
 def test_no_measurement(self):self.assertEqual(len(candidates({})),24)
 def test_certain(self):
  for s in STATES:
   for p in PROFILES:
    d=diagnose({k:measure(s)[k] for k in p});self.assertTrue(set(d['certain'])<=faults(s)<=set(d['possible']))
 def test_abstain(self):self.assertIsNone(choose({'total':999},60,80)['mode'])
 def test_power(self):
  for r in adaptive()['rows']:self.assertLessEqual(r['power_w'],r['budget'])
 def test_robust_bound(self):
  for r in adaptive()['rows']:
   a,b,s,_=r['truth'];u,v=MODES[r['mode']];self.assertLessEqual(r['guaranteed_flow'],60*s*(a*u+b*v))
 def test_optimal(self):
  for r in adaptive()['rows']:
   states=candidates(r['observation']); scores=[]
   for u,v in ((0,0),(1,0),(0,1),(1,1)):
    if 40*(u+v)<=r['budget']:scores.append((min(r['demand'],min(60*s*(a*u+b*v) for a,b,s,_ in states)),-40*(u+v)))
   self.assertEqual((min(r['demand'],r['guaranteed_flow']),-r['power_w']),max(scores))
 def test_healthy(self):self.assertEqual(choose(measure((1,1,1,0)),120,80)['guaranteed_flow'],120)
 def test_degraded(self):self.assertEqual(choose(measure((1,0,1,0)),120,80)['status'],'degraded')
 def test_budget(self):self.assertEqual(choose(measure((1,1,1,0)),60,0)['mode'],'off')
