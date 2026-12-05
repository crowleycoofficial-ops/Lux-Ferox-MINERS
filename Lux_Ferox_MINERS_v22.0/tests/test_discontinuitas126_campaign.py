import unittest,json
from fractions import Fraction as F
from heterodoxia.engine import run as source_run
from mutatio_epistemica.campaign import run as prior_run
from discontinuitas.campaign import run,demo
from paradigma.engine import signature,groups
from discontinuitas.engine import inspect
class Discontinuitas126Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.prior=prior_run();cls.old=source_run()['cases'];cls.new=cls.prior['novitas']['new_cases'];cls.cases=cls.old+cls.new;cls.r=run(cls.prior);cls.models=cls.r['paradigma']['models'];cls.rows=cls.r['discontinuitas']['rows']
 def test_counts(self):self.assertEqual((len(self.old),len(self.new),len(self.rows)),(108,103,211))
 def test_mixed(self):self.assertEqual([m['combined']['mixed_signatures'] for m in self.models],[14,3,0])
 def test_min_errors(self):self.assertEqual([m['combined']['minimum_errors'] for m in self.models],[14,8,0])
 def test_heldout(self):self.assertEqual([(m['heldout']['correct'],m['heldout']['wrong'],m['heldout']['abstain']) for m in self.models],[(69,4,30),(98,5,0),(98,0,5)])
 def test_lookup_provenance(self):
  for m in self.models:
   g=groups(self.old,m['model']);byid={c['id']:c for c in self.new}
   for r in m['heldout']['rows']:
    vals={c['commutes'] for c in g.get(signature(byid[r['id']],m['model']),[])}
    self.assertEqual(r['prediction'],next(iter(vals)) if len(vals)==1 else None)
 def test_witness_count(self):self.assertEqual(len(self.r['anomalia']['witnesses']),17)
 def test_witnesses(self):
  cases={c['id']:c for c in self.cases}
  for r in self.r['anomalia']['witnesses']:
   a,b=(cases[r[k]['id']] for k in ('commuting','noncommuting'));self.assertTrue(a['commutes']);self.assertFalse(b['commutes']);self.assertEqual(signature(a,r['model']),signature(b,r['model']))
 def test_defects(self):
  for c,r in zip(self.cases,self.rows):self.assertEqual(c['defect'],r['defect']);self.assertEqual(c['commutes'],r['commutes'])
 def test_norm(self):self.assertEqual(max(F(r['induced_infinity_norm']) for r in self.rows),F(2,9))
 def test_norm_attainment(self):
  for r in self.rows:
   x=list(map(F,r['unit_box_witness']));d=[list(map(F,row)) for row in r['defect']];err=[sum(a*b for a,b in zip(row,x)) for row in d];self.assertEqual(max(map(abs,err)),F(r['induced_infinity_norm']));self.assertTrue(all(abs(v)==1 for v in x))
 def test_commutation(self):self.assertEqual(sum(r['commutes'] for r in self.rows),22)
 def test_cross_profile(self):
  for r in self.rows:
   c=r['cross_degrees'];h=len(c)//2;self.assertEqual(r['commutes'],len(set(c[:h]))==len(set(c[h:]))==1)
 def test_negative(self):
  c=dict(self.cases[0]);c['defect']=[['1']*c['n']]*2
  with self.assertRaises(ValueError):inspect(c)
 def test_replay(self):self.assertEqual(self.r,run(self.prior));self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['discontinuitas126_replay'],'PASS');self.assertEqual(r['repeat']['cost_units'],0)
