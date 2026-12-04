import json,unittest
from fractions import Fraction as F
from lex_technologica.engine import run as lex
from capitalis.engine import run as capital,cashflow,PLANS
from utilitas.engine import run as utility
from utilitas.campaign import run
from praxis.engine import VARIANTS,SCENARIOS
class Realisatio156Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.c=cls.r['capitalis'];cls.u=cls.r['utilitas'];cls.l=cls.r['lex_technologica']
 def test_legal_provenance(self):
  self.assertEqual(len(self.l['references']),5);self.assertEqual(sum(bool(x['source']) for x in self.l['references']),4)
 def test_no_legal_approval(self):
  self.assertFalse(self.l['legal_approval']);self.assertFalse(self.l['certification']);self.assertTrue(all(x['applicability']=='UNDETERMINED' for x in self.l['references']))
 def test_proxy_not_regulatory(self):
  for v,x in self.l['thermal_proxy'].items():self.assertEqual(F(x['reciprocal_u_proxy']),1/VARIANTS[v][0]);self.assertEqual(x['legal_status'],'UNDETERMINED')
 def test_proxy_threshold(self):self.assertTrue(all(not x['comparison_to_3_2_proxy_only'] for x in self.l['thermal_proxy'].values()))
 def test_schedule_count(self):self.assertEqual(self.c['schedule_count'],72);self.assertEqual(len({(r['variant'],r['scenario'],r['basis'],r['plan']) for r in self.c['rows']}),72)
 def test_amortization(self):
  for r in self.c['rows']:
   self.assertEqual(F(r['cashflows'][-1]['balance']),0);self.assertEqual(sum(F(x['principal']) for x in r['cashflows']),F(r['loan']));self.assertTrue(all(F(x['balance'])>=0 for x in r['cashflows']))
 def test_cashflow_identity(self):
  for r in self.c['rows']:
   self.assertEqual(F(r['cashflows'][-1]['cumulative_after_initial_equity']),15*F(r['annual_net'])-F(r['loan'])-F(r['interest_total']))
 def test_reserve(self):
  for r in self.c['rows']:
   reserve=F(r['minimum_additional_reserve']);self.assertEqual(reserve,-min(F(0),*(F(x['cumulative_after_initial_equity']) for x in r['cashflows'])));self.assertTrue(all(reserve+F(x['cumulative_after_initial_equity'])>=0 for x in r['cashflows']))
 def test_cash_no_dscr(self):
  for r in self.c['rows']:
   if r['plan']=='cash':self.assertIsNone(r['dscr']);self.assertIsNone(r['dscr_target_met']);self.assertEqual(r['equity_npv_at_common_hypothetical_discount'],r['unlevered_npv'])
 def test_finance_does_not_change_project_npv(self):
  for v in VARIANTS:
   for s in SCENARIOS:
    for b in ('nominal','conservative'):self.assertEqual(len({r['unlevered_npv'] for r in self.c['rows'] if (r['variant'],r['scenario'],r['basis'])==(v,s,b)}),1)
 def test_loan_duration_tradeoff(self):
  a=cashflow('A','central','conservative','60pct_7yr');b=cashflow('A','central','conservative','60pct_12yr');self.assertFalse(a['dscr_target_met']);self.assertTrue(b['dscr_target_met']);self.assertGreater(F(b['interest_total']),F(a['interest_total']))
 def test_leverage_reserve(self):self.assertGreater(F(cashflow('B','central','conservative','80pct_7yr')['total_initial_equity_plus_reserve']),F(cashflow('B','central','conservative','60pct_7yr')['total_initial_equity_plus_reserve']))
 def test_invalid_basis(self):
  with self.assertRaises(ValueError):cashflow('A','central','unknown','cash')
 def test_carbon_count(self):self.assertEqual(len(self.u['rows']),54)
 def test_carbon_identity(self):
  for r in self.u['rows']:self.assertEqual(F(r['net_avoided_kg_co2e']),F(r['lifetime_heat_saved_kwh'])*F(r['factor'])-F(r['embodied_kg_co2e']));self.assertEqual(F(r['break_even_factor'])*F(r['lifetime_heat_saved_kwh']),F(r['embodied_kg_co2e']))
 def test_carbon_can_be_negative(self):self.assertTrue(any(F(x['net_avoided_kg_co2e'])<0 for x in self.u['rows']));self.assertTrue(any(F(x['net_avoided_kg_co2e'])>0 for x in self.u['rows']))
 def test_pareto(self):self.assertEqual(self.u['central_pareto'],['A','B','C'])
 def test_roundtrip(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)));self.assertFalse(self.r['physical_validation']);self.assertFalse(self.r['actual_approval'])
