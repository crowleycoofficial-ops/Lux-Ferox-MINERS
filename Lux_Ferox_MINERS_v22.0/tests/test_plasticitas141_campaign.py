import unittest,json
from fractions import Fraction as F
from ego_scientificum.engine import PATHS,REGIMES,RULES,weights,trajectory,update,accuracy
from inertia_institutionalis.engine import actions
from plasticitas_epistemica.campaign import run
class Plasticitas141Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run()
 def test_counts(self):self.assertEqual((len(PATHS),len(REGIMES)),(256,8))
 def test_weights(self):self.assertTrue(all(sum(weights(z))==1 for z in REGIMES.values()))
 def test_bayes(self):self.assertEqual(update(F(1,2),1,'STATIC'),F(3,4))
 def test_anchor(self):self.assertEqual(trajectory((1,)*8,'ANCHOR_LOW')[0][0],F(1,10))
 def test_asymmetry(self):self.assertEqual(update(F(1,2),0,'ASYM_LOW'),F(1,10))
 def test_mirror(self):self.assertTrue(self.r['ego_scientificum']['mirror_accuracy_exact'])
 def test_tie(self):self.assertEqual(accuracy(F(1,2),0),F(1,2))
 def test_hazard(self):self.assertEqual(trajectory((1,)*8,'HAZARD_1_8')[1][0],F(11,16))
 def test_memoryless(self):self.assertTrue(all(pre==F(1,2) for pre,_ in trajectory((1,)*8,'MEMORYLESS')))
 def test_no_future(self):
  for rule in RULES:self.assertEqual(trajectory((1,)*8,rule)[:4],trajectory((1,)*4+(0,)*4,rule)[:4])
 def test_actions(self):self.assertEqual(actions((F(3,4),F(1,4)),F(0)),(1,0))
 def test_switch_cost(self):self.assertEqual(actions((F(3,4),F(1,4)),F(3,4)),(0,0))
 def test_tie_switch(self):self.assertEqual(actions((F(5,8),),F(1,4)),(0,))
 def test_invalid(self):
  with self.assertRaises(ValueError):actions((F(2),),F(0))
 def test_metrics(self):
  for rows in self.r['plasticitas_epistemica']['rows'].values():
   for row in rows.values():self.assertTrue(all(0<=F(row[m])<=1 for m in ('state_accuracy','predictive_brier','state_brier')))
 def test_memoryless_accuracy(self):
  for rows in self.r['plasticitas_epistemica']['rows'].values():self.assertEqual(F(rows['MEMORYLESS']['state_accuracy']),F(3,4))
 def test_serialization(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_copy(self):r=run();r.clear();self.assertIn('schema',run())
