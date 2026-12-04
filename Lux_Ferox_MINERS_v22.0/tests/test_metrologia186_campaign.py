import unittest
from fractions import Fraction as F
from metrologia_experimentalis.engine import calibrate,correct,run as m
from incertitudo_experimentalis.engine import propagate,run as u
from validatio_empirica.engine import assess,run as v
class Metrology(unittest.TestCase):
 def test_cal(self): self.assertEqual(calibrate([(0,2),(100,112)]),(F(11,10),F(2)))
 def test_span(self): self.assertEqual(correct(101,(F(1),F(0)),(0,100),1,0)['status'],'out_of_range')
 def test_resolution(self): self.assertEqual(correct(50,(F(2),F(0)),(0,100),1,0)['resolution_bound'],1)
 def test_bad_cal(self):
  with self.assertRaises(ValueError): calibrate([(1,2),(1,3)])
 def test_grid(self):
  for r in m()['rows']:
   if 0<=r['raw']<=100: self.assertEqual(F(r['value']),F(r['slope'])*r['raw']+r['offset'])
   else: self.assertEqual(r['status'],'out_of_range')
 def test_covariance(self): self.assertEqual(propagate(1,1,2,3,1)['variance'],'25')
 def test_cancel(self): self.assertEqual(propagate(1,-1,2,2,1)['variance'],'0')
 def test_invalid_rho(self):
  with self.assertRaises(ValueError): propagate(1,1,2,3,2)
 def test_variances(self):
  for r in u()['rows']:
   rho=F(r['rho']); s=r['sign']; q=r['u2']; self.assertEqual(F(r['variance']),(2+s*q*rho)**2+q*q*(1-rho*rho))
 def test_boundary(self): self.assertEqual(assess(80,83,3)['status'],'consistent')
 def test_outside(self): self.assertEqual(assess(80,84,3)['status'],'inconsistent')
 def test_dependence(self): self.assertEqual(assess(80,80,0,independent=False)['status'],'not_independent')
 def test_evidence(self): self.assertTrue(all(not r['physical_validation'] for r in v()['rows']))
 def test_grid_validation(self):
  for r in v()['rows']: self.assertEqual(r['status'],'not_independent' if not r['independent'] else 'consistent' if abs(r['observed']-80)<=r['bound'] else 'inconsistent')
