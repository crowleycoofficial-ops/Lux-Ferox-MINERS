import unittest
from fractions import Fraction as F
from couplatio.engine import simulate,run as c
from stabilitas.engine import run as s,assess
from resilientia_systemica.engine import run as r,evaluate
from integratio_systemica.engine import run as i
from interoperabilitas.engine import assess as interface
from interdependentia.engine import propagate
class StabilityTests(unittest.TestCase):
 def test_counts(self): self.assertEqual((len(c()['rows']),len(s()['rows']),len(r()['rows'])),(8,8,27))
 def test_closed_form(self):
  for row in s()['rows']:
   p=F(row['pole']); self.assertEqual(list(map(F,row['trajectory'])),[80-80*p**t for t in range(13)])
 def test_boundary(self): self.assertEqual(assess(simulate(F(1,2),F(3)))['status'],'marginal')
 def test_unstable(self): self.assertEqual(assess(simulate(F(1,2),F(5)))['status'],'unstable')
 def test_stable(self): self.assertEqual(assess(simulate(F(3,4),F(5)))['status'],'asymptotic')
 def test_bad_trace(self):
  row=simulate(F(1,2),F(1));row['trajectory'][1]='999'
  with self.assertRaises(ValueError): assess(row)
 def test_common(self):
  for a in ('single','parallel','redundant'): self.assertEqual(evaluate(a,'supply',100)['outage_hours'],5)
 def test_redundant(self): self.assertEqual(evaluate('redundant','drive_0',100)['qualified_hours'],12)
 def test_degraded(self): self.assertEqual(evaluate('parallel','drive_0',100)['unmet_volume_m3'],200)
 def test_restore(self): self.assertEqual(evaluate('single','drive_0',100)['restored_at_h'],8)
 def test_partition(self):
  for row in r()['rows']: self.assertEqual(sum(row[k] for k in ('qualified_hours','degraded_hours','outage_hours')),12)
 def test_integration_count(self): self.assertEqual(i()['counts'],{'total':504,'eligible':18,'qualified':10})
 def test_unknown(self): self.assertEqual(interface('unknown_protocol',120,120)['status'],'unknown')
 def test_aggregate(self): self.assertEqual(interface('high_flow',80,120)['status'],'incompatible')
 def test_propagation(self): self.assertFalse(propagate(['supply'])['service_available'])
