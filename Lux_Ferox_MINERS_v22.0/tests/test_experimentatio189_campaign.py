import unittest,itertools
from designatio_experimenti.engine import *
from laboratorium_automatum.engine import acquire,verify,verify_chain,update
from experimentatio_automata.engine import select,session,run
class TestExperimentatio189(unittest.TestCase):
 def test_predictions(self): self.assertEqual([[predict(h,e) for h in HYPOTHESES] for e in EXPERIMENTS],[[0,0,10,0],[40,20,50,20],[80,40,90,20],[40,20,40,20]])
 def test_partition(self):
  for e in EXPERIMENTS:
   m=metrics(e); self.assertEqual(m['separated_pairs'],sum(predict(a,e)!=predict(b,e) for a,b in itertools.combinations(HYPOTHESES,2)))
 def test_high(self): self.assertEqual(metrics('high')['worst_remaining'],1)
 def test_invalid(self):
  with self.assertRaises(ValueError): predict('unknown','idle')
 def test_duplicate(self):
  with self.assertRaises(ValueError): partition('low',['nominal','nominal'])
 def test_record(self): self.assertTrue(verify(acquire('low','nominal')))
 def test_tamper(self):
  r=acquire('low','nominal');r['observation']='99';self.assertFalse(verify(r))
 def test_chain(self):
  a=acquire('low','nominal');b=acquire('high','nominal',a);self.assertTrue(verify_chain([a,b]));self.assertFalse(verify_chain([b,a]))
 def test_update(self): self.assertEqual(update(HYPOTHESES,'low',20),('restriction','motor_loss'))
 def test_inconsistent(self): self.assertEqual(update(HYPOTHESES,'low',99),())
 def test_selection(self): self.assertEqual(select(HYPOTHESES,4,3,8)['experiment'],'high')
 def test_no_resources(self): self.assertIsNone(select(HYPOTHESES,0,0,0)['experiment'])
 def test_invalid_budget(self):
  with self.assertRaises(ValueError): select(HYPOTHESES,-1,0,0)
 def test_all_sessions(self):
  for r in run():
   self.assertIn(r['truth'],r['hypotheses']);self.assertTrue(r['chain_valid']);self.assertTrue(all(x>=0 for x in r['remaining_resources']));self.assertEqual(len(r['records']),len({x['experiment'] for x in r['records']}));self.assertEqual([a-b for a,b in zip(r['initial_resources'],r['remaining_resources'])],[sum(x[k] for x in r['records']) for k in ('cost_eur','duration_min','energy_wh')])
 def test_exhaustive_selection(self):
  for n in range(2,5):
   for hs in itertools.combinations(HYPOTHESES,n):
    for b,t,w in itertools.product(range(9),range(5),range(9)):
     candidates=[]
     for e,(_,c,d,f) in EXPERIMENTS.items():
      counts=[sum(predict(x,e)==predict(h,e) for x in hs) for h in hs]; worst=max(counts); pairs=sum(predict(x,e)!=predict(y,e) for x,y in itertools.combinations(hs,2))
      if c<=b and d<=t and f<=w and worst<n:candidates.append((worst,-pairs,c,d,f,e))
     self.assertEqual(select(hs,b,t,w)['experiment'],min(candidates)[-1] if candidates else None)
