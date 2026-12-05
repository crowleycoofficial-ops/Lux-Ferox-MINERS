import json,unittest
from fractions import Fraction as F
from heterodoxia.engine import run as source_run,HYPOTHESES,canonical
from perturbatio.campaign import run as prior_run
from mutatio_epistemica.campaign import run,demo
from novitas.engine import key,cross_signature,signature
class Dynamica123Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.prior=prior_run();cls.source=source_run();cls.r=run(cls.prior);cls.n=cls.r['novitas'];cls.m=cls.r['mutatio_epistemica'];cls.s=cls.r['stagnatio']['rows']
 def test_counts(self):self.assertEqual([x['distinct_evidence'] for x in self.s],[118,156,161,162])
 def test_saturation(self):self.assertEqual([x['delta_evidence'] for x in self.s],[118,38,5,1])
 def test_marginal(self):
  for x in self.s:self.assertEqual(F(x['marginal_evidence_per_trial']),F(x['delta_evidence'],x['delta_trials']))
 def test_unique(self):
  old={key(c) for c in self.source['cases']};new={key(c) for c in self.n['new_cases']};self.assertEqual(len(new),103);self.assertFalse(old&new)
 def test_canonical(self):
  for c in self.n['new_cases']:self.assertEqual(key(c)[1],canonical(c['n'],key(c)[1]))
 def test_provenance(self):
  origins={(r['source'],r['kind']):r for r in self.prior['perturbatio']['rows']}
  for c in self.n['new_cases']:
   r=origins[c['origin']['source'],c['origin']['kind']];self.assertEqual(c['edges'],r['after_edges']);self.assertEqual(c['refutes'],r['after_refutes'])
 def test_signatures(self):
  allc=self.source['cases']+self.n['new_cases'];self.assertEqual(len({cross_signature(c) for c in allc}),30);self.assertEqual(len({signature(c) for c in allc}),8)
 def test_novel_flags(self):
  self.assertEqual(sum(r['new_cross_signature'] for r in self.n['rows']),2);self.assertEqual(sum(r['new_prediction_signature'] for r in self.n['rows']),2);self.assertTrue(all(r['new_structure'] for r in self.n['rows']))
 def test_first_stage(self):
  t=self.m['history'][0];self.assertEqual(t['new_cases'],8);self.assertEqual(t['hypotheses']['regular_necessary']['status'],'UNTESTED');self.assertEqual(t['hypotheses']['regular_necessary']['abstain'],8)
 def test_tally(self):
  for stage in self.m['history']:
   for t in stage['hypotheses'].values():self.assertEqual(t['agree']+t['refute']+t['abstain'],stage['cumulative_cases'])
 def test_final(self):
  t=self.m['history'][-1]['hypotheses'];self.assertEqual([t[h]['refute'] for h in HYPOTHESES],[189,129,13,0]);self.assertEqual(t[HYPOTHESES[3]]['status'],'COMPATIBLE_ON_TESTS')
 def test_witness(self):
  cases={c['id']:c for c in self.source['cases']+self.n['new_cases']}
  for h,t in self.m['history'][-1]['hypotheses'].items():
   if t['refute']:
    w=t['first_counterexample'];self.assertIn(h,cases[w['id']]['refutes']);self.assertNotEqual(w['actual'],w['prediction']);self.assertEqual(w['defect'],cases[w['id']]['defect'])
   else:self.assertIsNone(t['first_counterexample'])
 def test_transitions(self):self.assertEqual(len(self.m['transitions']),6);self.assertEqual(sum(t['after']=='REFUTED' for t in self.m['transitions']),3)
 def test_replay(self):self.assertEqual(self.r,run(self.prior));self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['dynamica123_replay'],'PASS');self.assertEqual(r['repeat']['cost_units'],0)
