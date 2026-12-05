import unittest,itertools,copy
from collections import Counter
from designatio_experimenti.engine import HYPOTHESES,EXPERIMENTS,predict
from experimentatio_automata.engine import select
from laboratorium_automatum.engine import digest
from inventio_scientifica.engine import gaps,catalog
from circuitus_epistemicus.engine import session,verify,external_review
from autonomia_scientifica.engine import coordinate,run,verify_report

class Autonomia207Tests(unittest.TestCase):
 def test_catalog(self):
    self.assertEqual(len(catalog()),4); self.assertTrue(all(x['status']=='synthetic_hypothesis' for x in catalog()))
 def test_deficit(self):
    r=next(x for x in gaps(HYPOTHESES,(2,2,3))['experiments'] if x['experiment']=='high');self.assertEqual(r['deficit'],[2,1,5]);self.assertFalse(r['feasible'])
 def test_unavailable(self):
    d=gaps(HYPOTHESES,(9,9,9),('idle','low','reference')); self.assertNotEqual(d['selected'],'high');self.assertTrue(next(x for x in d['experiments'] if x['experiment']=='high')['missing_capability'])
 def test_selection_equivalence(self):
    for n in range(2,5):
     for hs in itertools.combinations(HYPOTHESES,n):
      for b,t,w in itertools.product(range(9),range(5),range(9)):
       self.assertEqual(gaps(hs,(b,t,w))['selected'],select(hs,b,t,w)['experiment'])
 def test_gap_validation(self):
    for hs,res,avail in [(('x',),(0,0,0),()),(HYPOTHESES,(-1,0,0),()),(HYPOTHESES,(1,1,1),('x',))]:
     with self.assertRaises(ValueError):gaps(hs,res,avail)
 def test_structural_gap(self):
    self.assertEqual(gaps(('restriction','motor_loss'),(9,9,9),used=('high',))['structurally_indistinguishable'],[['restriction','motor_loss']])
 def test_session(self):
    for h,b,a in itertools.product(HYPOTHESES,((0,0,0),(2,2,3),(4,3,8),(10,10,20)),(tuple(EXPERIMENTS),('idle','low','reference'))):
     r=session(h,b,a); self.assertIn(h,r['hypotheses']);self.assertTrue(verify(r));self.assertFalse(r['knowledge_promoted']);self.assertTrue(set(x['experiment'] for x in r['records'])<=set(a));self.assertTrue(all(x>=0 for x in r['remaining_resources']));self.assertEqual([x-y for x,y in zip(b,r['remaining_resources'])],[sum(z[k] for z in r['records']) for k in ('cost_eur','duration_min','energy_wh')])
 def test_tamper_rehash(self):
    r=session('nominal',(4,3,8));r['physical_validation']=True;r['sha256']=digest({k:v for k,v in r.items() if k!='sha256'});self.assertFalse(verify(r))
 def test_external_nonindependent(self):
    r=external_review(HYPOTHESES,'high',80,0);self.assertIsNone(r['conditional_candidates']); self.assertFalse(r['knowledge_promoted'])
 def test_external_independent(self):
    r=external_review(HYPOTHESES,'high',80,0,True);self.assertEqual(r['conditional_candidates'],['nominal']);self.assertFalse(r['physical_validation'])
 def test_external_out_of_model(self):
    self.assertEqual(external_review(HYPOTHESES,'high',999,0,True)['conditional_candidates'],[])
 def test_route_blocked_experiment(self):
    r=coordinate('restriction',(2,2,3),tuple(EXPERIMENTS),'equipped',6500,True);self.assertEqual(r['route'],'request_experimental_resources');self.assertIsNone(r['fabrication']);self.assertTrue(r['resource_requests'])
 def test_route_blocked_fabrication(self):
    for p in ('limited','no_test'):
     r=coordinate('nominal',(4,3,8),tuple(EXPERIMENTS),p,6500,True);self.assertEqual(r['route'],'request_fabrication_capability');self.assertIsNone(r['batch'])
 def test_batch_route(self):
    for cap,q,n in ((6500,True,9),(4500,True,7),(4500,False,6)):
     r=coordinate('nominal',(4,3,8),tuple(EXPERIMENTS),'equipped',cap,q);self.assertEqual(r['batch']['winner']['totals']['units'],n);self.assertTrue(verify_report(r));self.assertEqual(r['qualification'],'not_performed')
 def test_all_routes(self):
    rows=run();self.assertEqual(len(rows),192);self.assertEqual(Counter(x['route'] for x in rows),{'request_fabrication_capability':80,'request_experimental_resources':72,'partial_batch_plan_candidate':20,'batch_plan_candidate':20});self.assertTrue(all(verify_report(x) and not x['physical_validation'] and not x['physical_execution'] and not x['knowledge_promoted'] for x in rows))
 def test_report_tampering(self):
    r=coordinate('nominal',(4,3,8),tuple(EXPERIMENTS),'equipped',6500,True);r['batch']['winner']['totals']['units']=999;r['sha256']=digest({k:v for k,v in r.items() if k!='sha256'});self.assertFalse(verify_report(r))
