import unittest
from prognostica_materialis.engine import estimate,run as prognosis
from therapeutica_technica.engine import options,run as therapy
from autonomia_materialis.engine import choose,run
class TestMaterial(unittest.TestCase):
 def test_bounds(self): self.assertEqual(estimate(70,90,1,3)['earliest_h'],4)
 def test_unbounded(self): self.assertIsNone(estimate(0,10,0,0)['latest_h'])
 def test_crossed(self): self.assertEqual(estimate(95,105,1,3)['earliest_h'],0)
 def test_invalid(self):
  with self.assertRaises(ValueError): estimate(20,10,1,2)
 def test_prognosis_grid(self):
  for x in prognosis()['rows']:
   for w in range(x['wear'][0],x['wear'][1]+1):
    for r in range(x['rate'][0],x['rate'][1]+1):
     t=next((i for i in range(101) if w+i*r>=100),None)
     if t is not None: self.assertLessEqual(x['earliest_h'],t); self.assertTrue(x['latest_h'] is None or t<=x['latest_h'])
 def test_no_proof(self): self.assertEqual(choose((70,90),(1,3),1,500,True,False,100,24)['mode'],'retain')
 def test_replace(self): self.assertEqual(choose((70,90),(1,3),1,500,True,True,100,24)['mode'],'replace')
 def test_fabricate(self): self.assertEqual(choose((70,90),(1,3),0,500,True,True,100,24)['mode'],'refurbish')
 def test_no_actuation(self): self.assertTrue(all(not r['execution_authorized'] for r in run()['rows']))
 def test_grid(self):
  for x,y in zip(therapy()['rows'],run()['rows']):
   valid=[c for c in x['options'] if not c['blocked']]; self.assertEqual(y['guaranteed_service_h'],max(c['guaranteed_service_h'] for c in valid)); self.assertLessEqual(y['cost_eur'],x['budget']); self.assertGreaterEqual(y['raw_g_after_projected'],0); self.assertGreaterEqual(y['stock_after_projected'],0)
