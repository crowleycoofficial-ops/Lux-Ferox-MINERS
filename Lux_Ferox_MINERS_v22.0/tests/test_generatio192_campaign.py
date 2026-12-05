import unittest,itertools
from copy import deepcopy
from conceptio_generativa.engine import generate,concept,FANS,CONTROLLERS,HOUSINGS
from optimizatio_multiobjectiva.engine import objectives,dominates,pareto
from generatio_technologica.engine import assess,select,run,PROFILES
class TestGeneratio192(unittest.TestCase):
 def test_counts(self):
  cs=generate(); self.assertEqual(len(cs),54); self.assertEqual(len({c['id'] for c in cs}),54)
 def test_voltage(self): self.assertIn('voltage',concept('A',1,'c48','compact')['interface_rejections'])
 def test_envelope(self): self.assertIn('envelope',concept('B',3,'c24large','compact')['interface_rejections'])
 def test_count(self): self.assertIn('controller_count',concept('A',3,'c24small','wide')['interface_rejections'])
 def test_power(self): self.assertIn('controller_power',concept('C',3,'c48','wide')['interface_rejections'])
 def test_reference(self):
  c=concept('A',1,'c24small','compact'); self.assertEqual((c['flow_m3h'],c['power_w'],c['mass_g'],c['cost_eur']),(60,45,1700,150))
 def test_invalid(self):
  with self.assertRaises(ValueError): concept('A',True,'c24small','wide')
  with self.assertRaises(ValueError): select(0,100,200,'stocked')
  with self.assertRaises(ValueError): select(60,-1,200,'stocked')
 def test_dominance(self):
  self.assertTrue(dominates((1,2),(2,2))); self.assertFalse(dominates((1,2),(1,2))); self.assertFalse(dominates((1,3),(2,2)))
 def test_ties(self):
  c=concept('A',1,'c24small','compact'); d=dict(c,id='other'); self.assertEqual(len(pareto([c,d],60)),2)
 def test_empty(self): self.assertEqual(pareto([],60),[])
 def test_no_measurement(self): self.assertEqual(select(60,200,400,'unmeasured')['status'],'no_candidate')
 def test_no_tools(self):
  p=deepcopy(PROFILES['stocked']); p['tools']=[]; self.assertIn('tools',assess(concept('A',1,'c24small','compact'),200,400,p))
 def test_no_budget(self): self.assertEqual(select(60,200,0,'stocked')['status'],'no_candidate')
 def test_partial(self): self.assertEqual(select(180,100,200,'limited')['status'],'partial_model_service')
 def test_exhaustive(self):
  # Independent arithmetic and set-based strict-subset comparison via sorted objective pairs.
  cs=generate(); byid={c['id']:c for c in cs}; checks=0
  for r in run():
   p=PROFILES[r['profile']]; eligible=[]
   for c in cs:
    q,w,m,price,width,v,_=FANS[c['fan']]; cv,cp,cn,cw,cm,cc=CONTROLLERS[c['controller']]; hw,hq,hm,hc,material,_=HOUSINGS[c['housing']]; n=c['count']
    ok=(v==cv and n*w<=cp and n<=cn and n*width<=hw and n*w+cw<=r['power_limit_w'] and n*price+cc+hc<=r['budget_eur'] and n<=p['stock'][c['fan']] and c['controller'] in p['controllers'] and material<=p['material_g'] and 'driver' in p['tools'] and {'flow','power','mounting','replacement'}<=set(p['test_capabilities']))
    self.assertEqual(ok,c['id'] not in r['rejected']); checks+=1
    if ok: eligible.append((c['id'],(-min(n*q,hq,r['demand_m3h']),n*w+cw,n*m+cm+hm,n*price+cc+hc,m)))
   expected={i for i,a in eligible if not any(set(k for k,(x,y) in enumerate(zip(b,a)) if x>y)==set() and b!=a for j,b in eligible)}
   self.assertEqual(expected,set(r['pareto_ids'])); self.assertEqual(len(eligible),r['admissible_count']); self.assertEqual(min(eligible,key=lambda a:(a[1],a[0]))[0] if eligible else None,r['selected']['id'] if r['selected'] else None)
  self.assertEqual(checks,1944)
