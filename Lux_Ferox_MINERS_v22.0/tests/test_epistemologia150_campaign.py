import unittest,json,copy
from fractions import Fraction as F
from critica_interna.engine import audit_prior,proper_score
from critica_externa.engine import CASES,METHODS,reference,independent,predict,run as external
from epistemologia_computationalis.engine import run,claims,digest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Epistemologia150Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.prior=json.loads((ROOT/'examples/lot147/REPORT.json').read_text())['report'];cls.prior.pop('prior_report');cls.r=run(cls.prior);cls.b=cls.r['critica_externa']
 def test_prior(self):self.assertTrue(audit_prior(self.prior)['valid'])
 def test_bad_hash(self):
  p=copy.deepcopy(self.prior);p['autocorrectio']['claims'][0]['revision_sha256']='0'*64;self.assertFalse(audit_prior(p)['valid'])
 def test_forged_status(self):
  p=copy.deepcopy(self.prior);r=p['autocorrectio']['claims'][0];r['revision']['status']='NOT_REFUTED_ON_CORPUS';r['revision_sha256']=digest(r['revision']);self.assertFalse(audit_prior(p)['valid'])
 def test_missing_claim(self):
  p=copy.deepcopy(self.prior);p['autocorrectio']['claims'].pop();self.assertFalse(audit_prior(p)['valid'])
 def test_score_identity(self):self.assertEqual(proper_score()['exact'],35)
 def test_proper_minimum(self):
  for r in proper_score()['rows']:self.assertEqual(F(r['expected_brier'])==F(r['irreducible']),F(r['p'])==F(r['q']))
 def test_independent(self):
  for v in CASES.values():self.assertEqual(reference(v),independent(v))
 def test_reference_bounds(self):
  for v in CASES.values():
   y=reference(v);self.assertTrue(all(0<=x<=1 for x in y));self.assertTrue(all(a>=b for a,b in zip(y,y[1:])))
 def test_counts(self):self.assertEqual((len(self.b['rows']),self.b['reference_crosschecks']),(8,48))
 def test_collision(self):self.assertEqual(self.b['collisions'][0]['distinct_futures'],3)
 def test_linear(self):self.assertEqual(self.b['summary']['LINEAR']['bounds_violations'],6)
 def test_geometric(self):self.assertEqual(self.b['summary']['GEOMETRIC']['test_exact'],5)
 def test_two_modes(self):self.assertEqual(self.b['summary']['TWO_MODES']['abstentions'],2);self.assertEqual(self.b['summary']['TWO_MODES']['test_exact'],4)
 def test_unsupported(self):self.assertIsNone(predict('TWO_MODES',F(1),F(7,8)))
 def test_unknown(self):
  with self.assertRaises(ValueError):predict('unknown',F(1),F(1))
 def test_claims(self):
  e=self.r['epistemologia_computationalis'];self.assertEqual(e['refuted'],3)
  for x in e['claims']:
   self.assertEqual(digest(x['initial']),x['revision']['previous_sha256']);self.assertEqual(digest(x['revision']),x['revision_sha256'])
   for w in x['revision']['witnesses']:self.assertEqual(w['row_sha256'],digest(self.b['rows'][w['case']]))
 def test_not_proven(self):self.assertEqual(self.r['epistemologia_computationalis']['claims'][2]['revision']['status'],'NOT_REFUTED_ON_CORPUS')
 def test_json(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
