import unittest,json
from fractions import Fraction as F
from robustitas_bayesiana.engine import priors,PROTOCOLS
from observabilitas_ii.engine import information
from validatio_transversalis.engine import probability,trajectory,REGIMES,RULES
from validatio_transversalis.campaign import run
class Robustitas138Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.b=cls.r['robustitas_bayesiana'];cls.o=cls.r['observabilitas_ii'];cls.v=cls.r['validatio_transversalis']
 def test_priors(self):self.assertEqual(len(priors()),35);self.assertTrue(all(sum(p)==1 and min(p)>0 for p in priors()))
 def test_uniform_present(self):self.assertIn((F(1,4),)*4,priors())
 def test_protocol_cost(self):self.assertTrue(all(r['cost']==8 for row in self.b['rows'] for r in row['protocols']))
 def test_prior_effect(self):self.assertGreater(sum(x>0 for x in self.b['map_wins']),1)
 def test_protocol_counts(self):self.assertEqual(sum(len(x['protocols']) for x in self.b['rows']),140)
 def test_data_processing(self):self.assertEqual(sum(x['data_processing_checks'] for x in self.o['rows']),105)
 def test_label_erasure(self):self.assertTrue(all(abs(x['uniform_pooled_bits'])<1e-12 for x in self.o['rows'][:2]))
 def test_invalid_channel(self):
  with self.assertRaises(ValueError):information(priors()[0],[(F(0),)*4])
 def test_prob(self):self.assertEqual(probability(-2),F(1,10));self.assertEqual(probability(1),F(3,4))
 def test_bayes(self):self.assertEqual(trajectory((1,)*8,'BAYES')[0],(F(1,2),F(3,4)))
 def test_reset(self):self.assertEqual(trajectory((1,)*8,'RESET')[4][0],F(1,2))
 def test_prior_fort(self):self.assertEqual(trajectory((1,)*8,'PRIOR_FORT')[0][0],F(1,10))
 def test_asymmetry(self):self.assertEqual(trajectory((0,)*8,'ASYMETRIE')[0][1],F(1,10))
 def test_path_counts(self):self.assertEqual(self.v['path_evaluations'],4096)
 def test_brier_bounds(self):self.assertTrue(all(0<=F(r['predictive_brier'])<=1 for rows in self.v['rows'].values() for r in rows.values()))
 def test_serialization(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_defensive_copy(self):r=run();r.clear();self.assertIn('schema',run())
