import unittest,json
from fractions import Fraction as F
from autocorrectio.campaign import run
from autocorrectio.engine import digest,corrections
from metaheuristica.engine import HOLDOUT,compare,means
from introspectio.engine import winners,audit,METRICS
from memoria_adaptiva.engine import RULES,SCENARIOS,scenario_weights
class Reflex147Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.m=cls.r['metaheuristica'];cls.rows=cls.m['test_rows']
 def test_counts(self):self.assertEqual((self.m['train_count'],self.m['test_count'],self.m['path_evaluations']),(12,8,12288))
 def test_holdout(self):self.assertTrue(set(HOLDOUT.values()).isdisjoint(SCENARIOS.values()))
 def test_weights(self):self.assertTrue(all(sum(scenario_weights(z,p))==1 for z,p in HOLDOUT.values()))
 def test_scores(self):self.assertTrue(all(0<=F(v)<=1 for row in self.rows.values() for r in row.values() for v in r.values()))
 def test_mirror(self):
  for k in HOLDOUT:
   if k.endswith('_0'):self.assertEqual(self.rows[k],self.rows[k[:-1]+'1'])
 def test_train_selection(self):
  for m in METRICS:self.assertIn(self.m['selected_on_train'][m],winners(self.m['train_means'],m))
 def test_test_selection(self):
  for m in METRICS:self.assertEqual(self.m['test_best_fixed'][m],winners(means(self.rows),m))
 def test_oracle(self):
  for row in self.m['test_means'].values():
   for m in METRICS:self.assertGreaterEqual(F(row[m]),F(self.m['test_per_case_oracle_lower_bound'][m]))
 def test_overlap(self):
  with self.assertRaises(ValueError):compare(self.rows,self.rows)
 def test_empty(self):
  with self.assertRaises(ValueError):means({})
 def test_metric(self):
  with self.assertRaises(ValueError):winners(next(iter(self.rows.values())),'wrong')
 def test_witness(self):
  for rec in self.r['autocorrectio']['claims']:
   rev=rec['revision'];self.assertEqual(rev['previous_sha256'],digest(rec['initial']));self.assertEqual(rec['revision_sha256'],digest(rev));self.assertEqual(rev['corpus_sha256'],digest(self.rows))
   for w in rev['witnesses']:self.assertGreater(F(w['left']),F(w['right']));self.assertEqual(w['row_sha256'],digest(self.rows[w['scenario']]))
 def test_no_proof(self):
  r=corrections({'x':{k:{m:'0' for m in METRICS} for k in RULES}});self.assertEqual(r['refuted'],0);self.assertTrue(all(c['revision']['status']=='NOT_REFUTED_ON_CORPUS' for c in r['claims']))
 def test_audit(self):self.assertEqual(audit(self.rows),self.r['introspectio']['heldout'])
 def test_regret(self):self.assertTrue(all(F(c['predictive_selected_state_regret'])>=0 for c in self.r['introspectio']['heldout']['cases'].values()))
 def test_copy(self):r=run();r.clear();self.assertIn('schema',run())
 def test_json(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
