import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from decompositio_functionalis.engine import run as decompose
from recompositio.engine import run,simulate,PRICES
from recompositio.crosscheck import verify
from architectura_evolutiva.engine import run as compare
from architectura_evolutiva.campaign import ArchitecturaWorld,run as campaign
class Architectura171Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.rows=run()['rows']
 def test_decomposition(self):self.assertEqual(len(decompose()['rows']),3)
 def test_coverage(self):
  for r in decompose()['rows']:self.assertEqual([len(x) for x in r['coverage'].values()],[1]*3)
 def test_mass_initial(self):self.assertTrue(all(r['mass_kg']==10 for r in decompose()['rows']))
 def test_counts(self):self.assertEqual(len(self.rows),84)
 def test_mass_balance(self):
  for r in self.rows:self.assertEqual(F(r['purchased_kg']),F(r['retired_kg']));self.assertEqual(F(r['retained_original_kg'])+F(r['retired_kg']),10)
 def test_service(self):
  for r in self.rows:self.assertTrue(0<=r['qualified_service_h']<=r['physical_service_h']<=1000);self.assertEqual(r['physical_service_h']+r['downtime_h'],1000)
 def test_cost(self):
  for r in self.rows:self.assertEqual(F(r['incremental_year_cost_eur']),r['intervention_eur']+F(r['energy_kwh'])*F(r['price_eur_kwh']))
 def test_unverified(self):
  for r in self.rows:
   if r['status']=='UNVERIFIED':self.assertEqual((r['qualified_service_h'],r['physical_service_h'],r['replaced_blocks']),(0,1000,[]))
 def test_unverified_count(self):self.assertEqual(sum(r['status']=='UNVERIFIED' for r in self.rows),18)
 def test_control(self):self.assertEqual(simulate('split','control_failure','model_qualified',PRICES[0])['retired_kg'],'1/2')
 def test_collateral(self):self.assertEqual(simulate('integral','protocol','model_qualified',PRICES[0])['collateral_functions'],['air','housing'])
 def test_no_collateral(self):self.assertTrue(all(not r['collateral_functions'] for r in self.rows if r['architecture']=='split'))
 def test_crosscheck(self):self.assertEqual(verify()['scalar_checks'],672)
 def test_fronts(self):
  for r in compare()['fronts']:
   if r['event']=='both_upgrades':self.assertEqual(r['front'],['cartridge'])
 def test_nochange(self):
  for r in compare()['fronts']:
   if r['event']=='no_change':self.assertEqual(len(r['front']),3)
 def test_invalid(self):
  with self.assertRaises(ValueError):simulate('split','protocol','bad',PRICES[0])
 def test_prior_missing(self):
  with tempfile.TemporaryDirectory() as d:
   w=ArchitecturaWorld(Path(d)/'db');head=w.init(33)
   with self.assertRaisesRegex(Exception,'prior report missing'):w.run_architectura171('main',head)
 def test_report_copy(self):
  r=campaign();r['residues'].clear();self.assertEqual(len(campaign()['residues']),3)
