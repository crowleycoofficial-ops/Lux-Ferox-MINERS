import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from durabilitas.engine import condition,REGIMES,run as durability
from reparabilitas.engine import action,EVENTS,POLICIES
from circulus_vitae.engine import run,simulate,PRICES
from circulus_vitae.campaign import VitaWorld

class Vita165Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.rows=run()['rows']
 def test_cardinality(self):self.assertEqual(len(self.rows),24)
 def test_years(self):self.assertEqual(sum(len(x['rows']) for x in self.rows),288)
 def test_life_threshold(self):
  for k,(b,m,_) in REGIMES.items():
   self.assertFalse(condition(k,b-1,m-1)['module_expired']);self.assertTrue(condition(k,b,m)['module_expired']);self.assertTrue(condition(k,b,m)['body_expired'])
 def test_invalid_age(self):
  with self.assertRaises(ValueError):condition('mild',-1,0)
 def test_invalid_policy(self):
  with self.assertRaises(ValueError):action('mild','other',0,0)
 def test_invalid_price(self):
  with self.assertRaises(ValueError):simulate('mild','modular',F(1))
 def test_no_early_repair(self):
  for k in REGIMES:
   for p in POLICIES:self.assertEqual(action(k,p,0,0),'none')
 def test_body_expiry_priority(self):self.assertEqual(action('nominal','modular',8,3),'replace')
 def test_module_only(self):self.assertEqual(action('nominal','modular',3,3),'repair')
 def test_failed_qualification(self):
  for r in self.rows:
   if r['policy']=='unqualified_fallback':
    s=simulate(r['regime'],'replace',F(r['price_eur_kwh']));self.assertEqual({k:v for k,v in r.items() if k!='policy'},{k:v for k,v in s.items() if k!='policy'})
 def test_mass(self):
  for r in self.rows:self.assertEqual(r['purchased_kg'],r['terril_kg']+r['retained_kg'])
 def test_service(self):
  for r in self.rows:self.assertEqual(r['service_h']+r['unmet_h'],12000)
 def test_no_service_after_failure(self):
  for r in self.rows:
   if r['policy']=='run_to_failure':self.assertEqual(r['service_h'],1000*min(REGIMES[r['regime']][:2]))
 def test_age_reset(self):
  for r in self.rows:
   for y in r['rows']:
    if y['event']=='replace':self.assertEqual((y['body_age'],y['module_age']),(0,0))
    elif y['event']=='repair':self.assertEqual(y['module_age'],0);self.assertGreater(y['body_age'],0)
 def test_energy(self):
  for r in self.rows:
   for y in r['rows']:self.assertEqual(F(y['energy_kwh']),y['service_h']*(F(1,5)+REGIMES[r['regime']][2]*y['module_age']))
 def test_tco(self):
  for r in self.rows:self.assertEqual(F(r['tco_eur']),600+600*r['replacements']+160*r['repairs']+F(r['electricity_kwh'])*F(r['price_eur_kwh']))
 def test_discount(self):
  for r in self.rows:self.assertLessEqual(F(r['discounted_cost_eur']),F(r['tco_eur']))
 def test_missing_prior(self):
  with tempfile.TemporaryDirectory() as d:
   w=VitaWorld(Path(d)/'world.db');head=w.init(31)
   with self.assertRaisesRegex(Exception,'prior report missing'):w.run_vita165('main',head)
 def test_calendar_crosscheck(self):
  from circulus_vitae.crosscheck import verify
  self.assertEqual(verify()['passed'],288)
