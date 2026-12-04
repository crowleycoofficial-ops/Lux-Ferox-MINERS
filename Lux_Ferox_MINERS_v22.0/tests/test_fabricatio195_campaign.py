import unittest
from itertools import product
from conceptio_generativa.engine import generate,concept
from processus_fabrilis.engine import plans
from assemblatio.engine import schedule,operations
from fabricatio_integrata.engine import select,run,inspect,ALL,evaluate,PROFILES_F
class TestFabricatio195(unittest.TestCase):
 def setUp(self): self.c=concept('A',1,'c24small','compact'); self.p=plans(self.c)[0]
 def test_counts(self): self.assertEqual(sum(len(plans(c)) for c in generate()),42)
 def test_mass(self):
  for c in generate():
   for p in plans(c): self.assertEqual(p['gross_g'],p['net_g']+p['residue_g']); self.assertGreater(p['residue_g'],0); self.assertEqual(p['recovery_credit_eur'],0)
 def test_yield(self): self.assertEqual([p['gross_g'] for p in plans(self.c)],[1250,1112])
 def test_tamper(self):
  with self.assertRaises(ValueError): plans({**self.c,'cost_eur':1})
 def test_schedule(self):
  for c in generate():
   for p in plans(c):
    s=schedule(operations(c,p),ALL); rows={o['id']:o for o in s['timeline']}; self.assertEqual(len(rows),5)
    for o in rows.values():
     for d in o['deps']: self.assertGreaterEqual(o['start'],rows[d]['end'])
     for b in rows.values():
      if o['id']!=b['id'] and o['station']==b['station']: self.assertTrue(o['end']<=b['start'] or b['end']<=o['start'])
 def test_parallel(self): self.assertEqual(schedule(operations(self.c,self.p),ALL)['duration_min'],47)
 def test_missing(self): self.assertEqual(schedule(operations(self.c,self.p),ALL-{'testbench'})['status'],'missing_equipment')
 def test_cycle(self):
  with self.assertRaises(ValueError): schedule([dict(id='a',minutes=1,station='s',deps=['a'])],{'s'})
 def test_bad_dependency(self):
  with self.assertRaises(ValueError): schedule([dict(id='a',minutes=1,station='s',deps=['b'])],{'s'})
 def test_inspection(self): self.assertEqual([inspect(x,1,98,102) for x in (100,102,105)],['conforming_in_model','indeterminate','nonconforming_in_model'])
 def test_inspection_bound(self): self.assertEqual(inspect(99,1,98,102),'conforming_in_model'); self.assertEqual(inspect(97,1,98,102),'indeterminate')
 def test_no_test(self): self.assertEqual(select(60,500,100,200,'no_test')['status'],'no_plan')
 def test_limited(self):
  r=select(180,500,100,200,'limited'); self.assertEqual(r['selected']['process']['route'],'efficient'); self.assertEqual(r['status'],'partial_model_service')
 def test_bounds(self): self.assertEqual(select(60,0,100,200,'equipped')['status'],'no_plan')
 def test_exhaustive(self):
  for r in run():
   rows=[evaluate(c,p,r['profile'],r['budget'],r['deadline'],r['power']) for c in generate() for p in plans(c)]; good=[a for a in rows if not a['reasons']]; self.assertEqual(r['admissible_count'],len(good)); w=r['selected']
   if not good: self.assertIsNone(w); continue
   self.assertIsNotNone(w); self.assertIn(w,good)
   def score(a): return (min(r['demand'],a['concept']['flow_m3h']),-a['concept']['power_w'],-a['cost_eur'],-a['process']['gross_g'],-a['schedule']['duration_min'])
   self.assertEqual(score(w),max(map(score,good))); self.assertFalse(w['physical_execution'])
