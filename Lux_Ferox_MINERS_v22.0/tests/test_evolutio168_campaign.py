import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from modularitas.engine import compatibility,run as matrix
from upgradabilitas.engine import run,simulate,PRICES,POLICIES,SCENARIOS
from obsolescentia.engine import compare,run as obsolete
from circulus_vitae.engine import simulate as prior
from upgradabilitas.crosscheck import verify
from durabilitas.engine import REGIMES
from obsolescentia.campaign import EvolutioWorld
class Evolutio168Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.rows=run()['rows']
 def test_matrix(self):self.assertEqual(len(matrix()['rows']),8)
 def test_fit(self):self.assertEqual(compatibility('existing','next'),'INCOMPATIBLE')
 def test_unknown(self):self.assertEqual(compatibility('existing','unverified'),'UNVERIFIED')
 def test_external_qualification(self):self.assertEqual(compatibility('existing','efficient',False),'UNVERIFIED')
 def test_counts(self):self.assertEqual((len(self.rows),sum(len(r['rows']) for r in self.rows)),(120,1440))
 def test_mass(self):
  for r in self.rows:self.assertEqual(r['purchased_kg'],r['retained_kg']+r['terril_kg'])
 def test_service(self):
  for r in self.rows:self.assertTrue(0<=r['qualified_service_h']<=r['physical_service_h']<=12000);self.assertEqual(r['qualified_service_h']+r['unmet_qualified_h'],12000)
 def test_cost(self):
  for r in self.rows:self.assertEqual(F(r['tco_eur']),F(r['purchase_eur'])+F(r['energy_kwh'])*F(r['price_eur_kwh']))
 def test_baseline(self):
  for regime in REGIMES:
   for e in PRICES:
    a=simulate(regime,'legacy','nominal',e);b=prior(regime,'modular',e)
    self.assertEqual((a['physical_service_h'],a['energy_kwh'],a['purchased_kg'],a['tco_eur'],a['discounted_cost_eur']),(b['service_h'],b['electricity_kwh'],b['purchased_kg'],b['tco_eur'],b['discounted_cost_eur']))
 def test_unqualified(self):
  for r in self.rows:
   if r['scenario'] in ('unqualified','combined'):
    self.assertTrue(all(y['module']=='legacy' for y in r['rows']));self.assertEqual(r['premature_events'],0)
 def test_legacy_contract(self):
  r=simulate('nominal','legacy','protocol_retired',PRICES[0]);self.assertEqual((r['physical_service_h'],r['qualified_service_h']),(11750,5950))
 def test_modern_contract(self):
  r=simulate('nominal','at_expiry','combined',PRICES[0]);self.assertEqual(r['qualified_service_h'],5950)
 def test_no_loss_when_available(self):
  r=simulate('nominal','at_expiry','protocol_retired',PRICES[0]);self.assertEqual(r['qualified_service_h'],11750)
 def test_break_even(self):
  a=simulate('nominal','legacy','nominal',PRICES[0]);b=simulate('nominal','at_expiry','nominal',PRICES[0]);self.assertEqual(F(compare(a,b)['undiscounted_break_even_eur_kwh']),F(48,119))
 def test_early(self):self.assertEqual(simulate('nominal','early_module','nominal',PRICES[0])['premature_events'],1)
 def test_crosscheck(self):self.assertEqual(verify()['passed'],1440)
 def test_invalid(self):
  with self.assertRaises(ValueError):simulate('nominal','unknown','nominal',PRICES[0])
 def test_missing_prior(self):
  with tempfile.TemporaryDirectory() as d:
   w=EvolutioWorld(Path(d)/'world.db');head=w.init(32)
   with self.assertRaisesRegex(Exception,'prior report missing'):w.run_evolutio168('main',head)
 def test_obsolete_counts(self):self.assertEqual(len(obsolete()['comparisons']),45)
