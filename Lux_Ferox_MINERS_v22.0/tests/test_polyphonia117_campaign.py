import unittest,json
from fractions import Fraction as F
from heterodoxia import engine as h
from polyphonia import engine as p
from agon_scientificus import engine as a
from fecunditas.campaign import run,demo
class TestPolyphonia117(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.panels=cls.r['polyphonia']['panels'];cls.metrics=cls.r['fecunditas']['metrics'];cls.summary=cls.r['fecunditas']['summary']
 def test_counts(self):self.assertEqual(len(self.panels),1344)
 def test_trials(self):self.assertEqual(sum(x['budget'] for x in self.panels),13440)
 def test_budget(self):
  for x in self.panels:self.assertEqual(len(x['selected']),x['budget']);self.assertEqual(len({s['id'] for s in x['selected']}),x['budget'])
 def test_valid_ids(self):
  ids={n:{c['id'] for c in h.corpus(n)} for n in (4,6)}
  for x in self.panels:self.assertTrue(all(s['id'] in ids[x['n']] for s in x['selected']))
 def test_round_robin(self):
  for x in self.panels:
   roles=p.PORTFOLIOS.get(x['strategy'],(x['strategy'],));self.assertEqual([s['profile'] for s in x['selected']],[roles[i%len(roles)] for i in range(x['budget'])])
 def test_prefix(self):
  for n in (4,6):
   for s in p.STRATEGIES:
    for seed in range(24):self.assertEqual(p.panel(n,s,seed,4)['selected'],p.panel(n,s,seed,16)['selected'][:4])
 def test_invalid(self):
  for args in [(8,'random',0,4),(4,'unknown',0,4),(4,'random',24,4),(4,'random',0,20)]:
   with self.assertRaises(ValueError):p.panel(*args)
 def test_no_outcome_leak(self):self.assertTrue(all(set(c)=={'id','n','edges','features'} for n in (4,6) for c in h.corpus(n)))
 def test_predictions(self):
  for row in self.r['agon_scientificus']['cases']:
   self.assertEqual(row['predictions']['cross_equitable_iff'],row['actual']);self.assertEqual(set(row['refuted']),{k for k,v in row['predictions'].items() if v is not None and v!=row['actual']})
 def test_disagreement(self):
  for r in self.r['agon_scientificus']['cases']:
   for pair in r['conflicts']:
    x,y=pair.split('|');self.assertIsNotNone(r['predictions'][x]);self.assertIsNotNone(r['predictions'][y]);self.assertNotEqual(r['predictions'][x],r['predictions'][y])
 def test_nested_hypotheses(self):self.assertEqual(self.r['agon_scientificus']['pairs'][0]['discriminating_cases'],0)
 def test_summary(self):self.assertEqual(len(self.summary),56);self.assertTrue(all(x['panels']==24 for x in self.summary))
 def test_credit(self):
  for x in self.metrics:self.assertEqual(sum(x['first_refutation_credit'].values()),len(x['refuted']))
 def test_efficiency(self):
  for x in self.summary:self.assertEqual(F(x['refutations_per_trial'])*x['budget'],F(x['mean_distinct_refutations']))
 def test_monotonicity(self):
  by={(x['n'],x['strategy'],x['seed'],x['budget']):set(x['refuted']) for x in self.metrics}
  for (n,s,seed,b),r in by.items():
   if b<16:self.assertLessEqual(r,by[n,s,seed,b+4])
 def test_replay(self):self.assertEqual(self.r,run())
 def test_json(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['polyphonia117_replay'],'PASS')
