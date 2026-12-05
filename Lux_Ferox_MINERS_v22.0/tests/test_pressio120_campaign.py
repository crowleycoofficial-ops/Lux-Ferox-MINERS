import json,unittest
from fractions import Fraction as F
from heterodoxia.engine import run as source_run,canonical,HYPOTHESES
from fecunditas.campaign import run as prior_run
from perturbatio.campaign import run,demo
from pressio.engine import cost
class TestPressio120(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.prior=prior_run();cls.source=source_run();cls.r=run(cls.prior);cls.rows=cls.r['pressio']['rows'];cls.cases={c['id']:c for c in cls.source['cases']};cls.pert=cls.r['perturbatio']['rows']
 def test_counts(self):self.assertEqual(len(self.rows),2688)
 def test_cost(self):
  for r in self.rows:self.assertEqual(r['spent'],sum(cost(self.cases[i],r['schedule']) for i in r['selected']));self.assertLessEqual(r['spent'],r['budget'])
 def test_unique(self):self.assertTrue(all(len(r['selected'])==len(set(r['selected'])) for r in self.rows))
 def test_unit(self):self.assertTrue(all(len(r['selected'])==r['budget'] for r in self.rows if r['schedule']=='unit'))
 def test_prefix_and_stop(self):
  panels={(p['n'],p['strategy'],p['seed']):[s['id'] for s in p['selected']] for p in self.prior['polyphonia']['panels'] if p['budget']==16}
  for r in self.rows:
   seq=panels[r['n'],r['strategy'],r['seed']];k=len(r['selected']);self.assertEqual(seq[:k],r['selected'])
   if k<len(seq):self.assertGreater(r['spent']+cost(self.cases[seq[k]],r['schedule']),r['budget'])
 def test_historical_unit(self):
  old={(m['n'],m['strategy'],m['seed'],m['budget']):m['refuted'] for m in self.prior['fecunditas']['metrics']}
  for r in self.rows:
   if r['schedule']=='unit':self.assertEqual(r['refuted'],old[r['n'],r['strategy'],r['seed'],r['budget']])
 def test_invalid_cost(self):
  with self.assertRaises(ValueError):cost(next(iter(self.cases.values())),'unknown')
 def test_summary(self):
  self.assertEqual(len(self.r['pressio']['summary']),56)
  for s in self.r['pressio']['summary']:
   rr=[r for r in self.rows if all(r[k]==s[k] for k in ('schedule','budget','strategy'))];self.assertEqual(s['panels'],48);self.assertEqual(F(s['mean_trials']),F(sum(len(r['selected']) for r in rr),48));self.assertEqual(s['all_three'],sum(len(r['refuted'])==3 for r in rr))
 def test_evidence(self):
  for g in self.r['anti_slop_scientificum']['groups']:
   self.assertEqual(g['trial_occurrences'],g['distinct_cases']+g['repeated_cases']);self.assertEqual(g['refutation_occurrences'],g['distinct_evidence_pairs']+g['repeated_evidence_pairs']);self.assertEqual(len({(e['case'],e['hypothesis']) for e in g['evidence']}),g['distinct_evidence_pairs'])
   for e in g['evidence']:self.assertIn(e['hypothesis'],self.cases[e['case']]['refutes'])
 def test_total_evidence(self):
  g=next(g for g in self.r['anti_slop_scientificum']['groups'] if g['schedule']=='unit' and g['budget']==16);self.assertEqual(g['distinct_cases'],108);self.assertEqual(g['distinct_evidence_pairs'],sum(len(c['refutes']) for c in self.cases.values()))
 def test_perturbation_count(self):self.assertEqual(len(self.pert),216)
 def test_edge_toggle(self):
  for r in self.pert:
   orig=set(map(tuple,self.cases[r['source']]['edges']));expected=canonical(r['n'],tuple(sorted(orig^{tuple(r['edge'])})));self.assertEqual(tuple(map(tuple,r['after_edges'])),expected)
 def test_internal(self):self.assertTrue(all(r['before']==r['after'] for r in self.pert if r['kind']=='internal'))
 def test_cross(self):
  rr=[r for r in self.pert if r['kind']=='cross'];self.assertEqual(sum(r['before']!=r['after'] for r in rr),30);self.assertTrue(all(not r['after'] for r in rr if r['before']))
 def test_h4(self):self.assertTrue(all(HYPOTHESES[3] not in r['after_refutes'] for r in self.pert))
 def test_witness(self):self.assertTrue(all((r['witness'] is None)==r['after'] for r in self.pert))
 def test_replay_json(self):self.assertEqual(self.r,run(self.prior));self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['pressio120_replay'],'PASS')
