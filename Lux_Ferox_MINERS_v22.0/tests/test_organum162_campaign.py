import unittest,json,tempfile
from pathlib import Path
from fractions import Fraction as F
from fluxus_industrialis.engine import run as flux,simulate
from fidelitas_industrialis.engine import run as reliability
from circularitas.engine import recover,run as circular
from circularitas.campaign import run,OrganumIndustrialeWorld
from scalabilitas.campaign import run as prior
from autocorrectio.engine import digest

class Organum162Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.rows=flux()['rows']
 def test_cardinality(self):self.assertEqual(len(self.rows),36)
 def test_weeks(self):self.assertEqual(sum(len(x['rows']) for x in self.rows),288)
 def test_weekly_mass(self):
  for x in self.rows:
   for r in x['rows']:self.assertEqual(F(r['opening_mass_kg'])+r['received_kg'],F(r['closing_mass_kg'])+4*r['sold'])
 def test_final_mass(self):
  for r in self.rows:self.assertEqual(250+r['received_kg'],4*(r['sold']+r['finished_units'])+sum(F(r[k]) for k in ('virgin_stock_kg','secondary_stock_kg','candidate_stock_kg','quarantine_kg','residue_kg')))
 def test_demand(self):
  for r in self.rows:self.assertEqual(r['sold']+r['backlog'],640)
 def test_yield(self):
  for r in self.rows:self.assertEqual(r['accepted'],F(4,5)*r['starts']);self.assertEqual(r['accepted'],r['sold']+r['finished_units'])
 def test_capacity(self):
  for r in self.rows:
   for w in r['rows']:self.assertLessEqual(w['starts'],w['capacity']);self.assertEqual(w['starts']%20,0)
 def test_nonnegative(self):
  for r in self.rows:
   for w in r['rows']:
    for k in ('virgin_stock_kg','secondary_stock_kg','candidate_stock_kg','quarantine_kg','residue_kg','backlog','finished_units'):self.assertGreaterEqual(F(w[k]),0)
 def test_failed_qualification(self):
  for r in self.rows:
   if r['recovery']=='failed_qualification':
    s=simulate(r['supply'],r['calendar'],'storage');self.assertEqual({k:v for k,v in r.items() if k!='recovery'},{k:v for k,v in s.items() if k!='recovery'})
 def test_recovery_capacity(self):self.assertEqual(recover('qualified_hypothesis',F(100))['processed'],50)
 def test_recovery_balance(self):
  for n in (0,10,50,100):
   r=recover('qualified_hypothesis',F(n));self.assertEqual(r['usable']+r['residue']+r['remaining'],n)
 def test_no_recovery_unqualified(self):self.assertEqual(recover('failed_qualification',F(100))['usable'],0)
 def test_electricity(self):
  for r in self.rows:self.assertEqual(F(r['electricity_kwh']),80+2*r['starts']+sum(F(w['processed_kg']) for w in r['rows'])/2)
 def test_cash(self):
  for r in self.rows:self.assertEqual(F(r['operating_cash_eur']),24*r['sold']-2000-3*r['starts']-F(r['electricity_kwh'])/5-sum(F(w['receipt_cost_eur'])+F(w['maintenance_eur']) for w in r['rows']))
 def test_fixed_receipts(self):
  for r in self.rows:self.assertEqual(r['received_kg'],simulate(r['supply'],'nominal','storage')['received_kg'])
 def test_reliability_calendar(self):self.assertEqual([x['available_starts'] for x in reliability()['rows']],[800,600,760,560])
 def test_nominal_recovery(self):
  a=simulate('normal','nominal','storage');b=simulate('normal','nominal','qualified_hypothesis');self.assertEqual(a['sold'],b['sold']);self.assertEqual(F(a['virgin_used_kg'])-F(b['virgin_used_kg']),280);self.assertEqual(F(b['electricity_kwh'])-F(a['electricity_kwh']),175)
 def test_prior(self):
  r=run();self.assertEqual(r['prior_sha256'],digest(prior()));self.assertEqual(r,json.loads(json.dumps(r)));self.assertFalse(r['physical_validation']);self.assertFalse(r['actual_approval'])
 def test_missing_prior(self):
  with tempfile.TemporaryDirectory() as d:
   w=OrganumIndustrialeWorld(Path(d)/'world.db');head=w.init(30)
   with self.assertRaisesRegex(Exception,'prior report missing'):w.run_organum162('main',head)
