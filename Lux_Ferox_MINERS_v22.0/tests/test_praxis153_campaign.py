import copy,json,unittest
from pathlib import Path
from fractions import Fraction as F
from praxis.engine import annuity, annual_energy,finance,run as praxis
from metrologia_ii.engine import interval,measure,reduction,run as metro,U
from maturitas_technologica.engine import run,disposition
from autocorrectio.engine import digest
ROOT=Path(__file__).resolve().parents[1]
class Praxis153Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.prior=json.loads((ROOT/'examples/lot150/REPORT.json').read_text())['report'];cls.prior.pop('prior_report');cls.r=run(cls.prior)
 def test_energy_units(self):self.assertEqual(annual_energy(F(2,5),F(45000)),900)
 def test_negative_energy(self):
  with self.assertRaises(ValueError):annual_energy(F(-1),F(3))
 def test_annuity_zero(self):self.assertEqual(annuity(F(0),7),7)
 def test_bad_annuity(self):
  with self.assertRaises(ValueError):annuity(F(0),0)
 def test_finance_checks(self):self.assertEqual(self.r['praxis']['npv_crosschecks'],9)
 def test_roi_not_npv(self):
  c=finance('C','central');self.assertGreater(F(c['roi_15yr_undiscounted']),0);self.assertLess(F(c['npv_eur']),0)
 def test_npv_not_debt_coverage(self):
  b=finance('B','central');self.assertTrue(b['npv_positive']);self.assertFalse(b['dscr_target_met'])
 def test_stress(self):
  self.assertTrue(all(not finance(v,'adverse')['npv_positive'] for v in ('A','B','C')))
  self.assertTrue(all(finance(v,'favorable')['dscr_target_met'] for v in ('A','B','C')))
 def test_debt_identity(self):
  f=finance('A','central');self.assertEqual(F(f['annual_debt_service_eur'])*annuity(F(1,20),7),720)
 def test_interval(self):self.assertEqual(interval(F(12),F(10)),(F(116,105),F(124,95)))
 def test_low_gradient(self):
  with self.assertRaises(ValueError):interval(F(1),F(1,2))
 def test_bounds(self):
  for p in ('nominal','bounded_bias'):
   for u in U.values():
    m=measure(u,p);self.assertTrue(m['consistent']);self.assertTrue(m['reference_in_all']);lo,hi=map(F,m['intersection']);self.assertLessEqual(lo,u);self.assertGreaterEqual(hi,u)
 def test_gross(self):
  for u in U.values():self.assertFalse(measure(u,'gross_error')['consistent'])
 def test_reduction(self):
  b=self.r['metrologia_ii'];self.assertEqual((b['measurement_count'],b['consistent_sets'],b['reference_interval_hits']),(36,8,32));self.assertTrue(all(r['status']=='SYNTHETIC_TARGET_MET' for r in b['reductions']['nominal'].values()))
 def test_propagation(self):
  b=self.r['metrologia_ii'];self.assertTrue(finance('A','central')['dscr_target_met']);self.assertFalse(b['conservative_finance_nominal_bounds']['A']['central']['dscr_target_met'])
 def test_non_compensation(self):
  m=self.r['maturitas_technologica'];self.assertEqual(len(m['negative_controls']),10)
  for c in m['negative_controls']:self.assertIn(c['decision'],('REVIEW_FAILED_CRITERION','EVIDENCE_MISSING'));self.assertEqual(c['decision'],disposition(c['gates']))
 def test_no_automatic_approval(self):
  m=self.r['maturitas_technologica'];self.assertFalse(m['real_approval']);self.assertFalse(m['physical_validation']);self.assertTrue(all(d['disposition']=='EVIDENCE_MISSING' for d in m['dossiers'].values()))
  self.assertEqual(disposition({k:'PASS' for k in ('numerical','physical','legal','financial','owner')}),'ALL_DECLARED_GATES_SATISFIED_NOT_AUTHORIZATION')
 def test_legal_provenance(self):
  for r in self.r['maturitas_technologica']['legal_register']:self.assertEqual(r['applicability'],'UNDETERMINED');self.assertTrue(r['evidence_needed'])
 def test_digest(self):
  for v,d in self.r['maturitas_technologica']['dossiers'].items():self.assertEqual(d['source_sha256']['praxis'],digest(self.r['praxis']['rows'][v]))
 def test_roundtrip(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_invalid_prior(self):
  with self.assertRaises(ValueError):run({'schema':'other'})
