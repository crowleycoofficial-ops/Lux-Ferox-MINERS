import unittest,json
from fractions import Fraction as F
from quaestio_optima.engine import probabilities,update,PRIOR,entropy
from experimentum_optimum.engine import protocol
from ignorantia_structuralis.campaign import run
class ExploratioTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.q=cls.r['quaestio_optima'];cls.e=cls.r['experimentum_optimum'];cls.i=cls.r['ignorantia_structuralis']
 def test_priors(self):self.assertEqual(sum(PRIOR),1);self.assertEqual(entropy(PRIOR),2)
 def test_laws(self):self.assertEqual(probabilities()[0],(F(1,4),F(1,2),F(1,2),F(1,4)))
 def test_update(self):self.assertEqual(update(PRIOR,probabilities()[0]),(F(3,8),(F(1,6),F(1,3),F(1,3),F(1,6))))
 def test_impossible(self):self.assertEqual(update(PRIOR,(F(0),)*4),(0,None))
 def test_invalid(self):
  with self.assertRaises(ValueError):protocol((9,0,0,0))
  with self.assertRaises(ValueError):update(PRIOR,(F(2),)*4)
 def test_observation(self):self.assertEqual(self.q['observational_information_bits'],0)
 def test_complements(self):
  for a,b in [('X0','X1'),('Y0','Y1')]:self.assertAlmostEqual(self.q['arms'][a]['information_bits'],self.q['arms'][b]['information_bits'])
 def test_empty(self):self.assertEqual(protocol((0,0,0,0))['map_accuracy'],'1/4');self.assertEqual(protocol((0,0,0,0))['information_bits'],0)
 def test_counts(self):self.assertEqual(self.e['protocol_count'],175);self.assertEqual(self.e['equal_cost_sensitivity']['protocol_count'],495)
 def test_budget(self):
  for b,r in self.e['budgets'].items():self.assertLessEqual(r['best']['cost'],int(b));self.assertTrue(all(x['information_bits']<=r['best']['information_bits']+1e-12 for x in self.e['rows'] if x['cost']<=int(b)))
 def test_one_draw(self):self.assertAlmostEqual(protocol((1,0,0,0))['information_bits'],self.q['arms']['X0']['information_bits'])
 def test_limit(self):self.assertEqual(self.i['minimum_expected_entropy_bits'],.5);self.assertEqual(self.i['maximum_map_accuracy'],'3/4');self.assertTrue(all(r['expected_entropy_bits']>=.5 for r in self.e['rows']))
 def test_classes(self):self.assertIn(['forward_xor','forward_monotone'],self.i['classes']);self.assertEqual(len(self.i['classes']),3)
 def test_couplings(self):
  for row in self.i['couplings']:
   a,b,c,d=map(F,row['joint']);self.assertEqual(a+b+c+d,1);self.assertEqual(c+d,F(1,4));self.assertEqual(b+d,F(3,4));self.assertEqual(b+c,F(row['p_change']))
 def test_serializable(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
