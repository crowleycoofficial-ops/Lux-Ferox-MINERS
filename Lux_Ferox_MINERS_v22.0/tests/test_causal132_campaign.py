import unittest,json
from fractions import Fraction as F
from causalitas.engine import MODELS,UNITS,evaluate,distribution
from contrafactualis.campaign import run,demo
class CausalTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.o=cls.r['causalitas'];cls.i=cls.r['interventio'];cls.c=cls.r['contrafactualis']
 def test_observational_classes(self):self.assertEqual(self.o['observational_classes'],1)
 def test_joint(self):
  for m in MODELS:self.assertEqual(distribution(m),{'00':F(3,8),'01':F(1,8),'10':F(1,8),'11':F(3,8)})
 def test_normalization(self):
  for m in MODELS:
   for x in (None,0,1):
    for y in (None,0,1):self.assertEqual(sum(distribution(m,x,y).values()),1)
 def test_interventional_classes(self):self.assertEqual(self.i['interventional_classes'],3)
 def test_effects(self):self.assertEqual([(v['ace_x_to_y'],v['ace_y_to_x']) for v in self.i['rows'].values()],[('1/2','0'),('0','0'),('0','1/2'),('1/2','0')])
 def test_forward_equivalence(self):self.assertEqual(self.i['rows']['forward_xor'],self.i['rows']['forward_monotone'])
 def test_clamping(self):
  for m in MODELS:
   for u in UNITS:
    for x in (0,1):
     for y in (0,1):self.assertEqual(evaluate(m,u,x,y),(x,y))
 def test_cf_xor(self):self.assertTrue(all(v['p_y_changes']=='1' for v in self.c['rows']['forward_xor']['conditional'].values()))
 def test_cf_monotone(self):self.assertEqual(self.c['rows']['forward_monotone']['conditional']['00']['p_y_changes'],'2/3');self.assertEqual(self.c['rows']['forward_monotone']['conditional']['01']['p_y_changes'],'0')
 def test_response_types(self):self.assertEqual([v['p_individual_effect_nonzero'] for v in self.c['rows'].values()],['1','0','0','1/2'])
 def test_sharp_bounds(self):self.assertEqual(self.c['sharp_bounds_forward'],['1/2','1'])
 def test_consistency(self):
  for m in MODELS:
   for u in UNITS:
    x,y=evaluate(m,u);self.assertEqual(evaluate(m,u,do_x=x),(x,y))
 def test_bad_input(self):
  for args in [('unknown',(0,0)),('forward_xor',(0,4)),('forward_xor',(0,0),2)]:
   with self.assertRaises(ValueError):evaluate(*args)
 def test_json(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['repeat']['cost_units'],0);self.assertEqual(r['integrity']['causal132_replay'],'PASS')
