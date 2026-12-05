import json,unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from catena_industrialis.engine import simulate,run as catena
from fabricabilitas.engine import inspect,batch,run as fabrication
from scalabilitas.engine import evaluate,run as scale
from scalabilitas.campaign import run,IndustrialisatioWorld
from autocorrectio.engine import digest
from utilitas.campaign import run as previous

class Industrial159Tests(unittest.TestCase):
 def test_supply_count(self):self.assertEqual(len(catena()['rows']),6)
 def test_weekly_balance(self):
  for x in catena()['rows']:
   for r in x['rows']:
    self.assertEqual(r['opening_stock']+sum(r['received']),r['issued']+r['closing_stock'])
    self.assertEqual(r['opening_backlog']+100,r['issued']+r['closing_backlog'])
 def test_supply_total_balance(self):
  for x in catena()['rows']:
   self.assertEqual(50+x['receipts'],x['issued']+x['closing_stock']);self.assertEqual(400,x['issued']+x['closing_backlog'])
 def test_normal_cost(self):
  a=simulate('single','normal');b=simulate('split','normal');self.assertEqual(a['issued'],b['issued']);self.assertEqual(F(b['receipt_cost_eur'])-F(a['receipt_cost_eur']),160)
 def test_independent_outage(self):self.assertEqual(simulate('split','primary_outage')['issued']-simulate('single','primary_outage')['issued'],80)
 def test_shared_outage(self):self.assertEqual(simulate('split','shared_outage')['closing_backlog'],simulate('single','shared_outage')['closing_backlog'])
 def test_inspection_boundaries(self):
  for sign in (-1,1):
   self.assertEqual(inspect(sign*8),'accepted');self.assertEqual(inspect(sign*9),'indeterminate');self.assertEqual(inspect(sign*12),'indeterminate');self.assertEqual(inspect(sign*13),'rejected')
 def test_batch_counts(self):
  for x in fabrication()['rows']:self.assertEqual(sum(x['counts'].values()),x['starts'])
 def test_expected_acceptance(self):self.assertEqual([x['counts']['accepted'] for x in fabrication()['rows']],[50,80,85])
 def test_material_balance(self):
  for p in ('workshop','series','volume'):
   for n in (0,1,19,20,21,100):
    x=batch(p,n);self.assertEqual(x['input_kg'],x['good_kg']+x['quarantine_kg']+F(x['recovery_candidate_kg'])+F(x['residue_kg']))
 def test_invalid_starts(self):
  for n in (-1,1.5,True):
   with self.assertRaises(ValueError):batch('series',n)
 def test_empty_batch(self):self.assertIsNone(batch('series',0)['mass_yield'])
 def test_scale_rows(self):self.assertEqual(len(scale()['rows']),9)
 def test_capacity_and_demand(self):
  for r in scale()['rows']:
   self.assertLessEqual(r['starts'],r['capacity']);self.assertEqual(r['sold']+r['unserved_demand'],r['demand']);self.assertEqual(r['sold']+r['unsold'],r['accepted'])
 def test_scale_cost(self):
  for r in scale()['rows']:
   self.assertEqual(F(r['cost_per_sold_eur'])*r['sold'],F(r['annual_cost_eur']));self.assertEqual(F(r['sales_eur'])-F(r['annual_cost_eur']),F(r['operating_surplus_eur']))
 def test_scale_utilization_tradeoff(self):
  self.assertLess(F(evaluate('workshop','small')['cost_per_sold_eur']),F(evaluate('volume','small')['cost_per_sold_eur']));self.assertLess(F(evaluate('volume','large')['cost_per_sold_eur']),F(evaluate('series','large')['cost_per_sold_eur']))
 def test_report_and_prior(self):
  r=run();self.assertEqual(r,json.loads(json.dumps(r)));self.assertEqual(r['prior_sha256'],digest(previous()));self.assertFalse(r['physical_validation']);self.assertFalse(r['actual_approval'])
 def test_missing_prior(self):
  with tempfile.TemporaryDirectory() as d:
   w=IndustrialisatioWorld(Path(d)/'world.db');head=w.init(29)
   with self.assertRaises(Exception) as e:w.run_industrialisatio159('main',head)
   self.assertIn('prior report missing',str(e.exception))
