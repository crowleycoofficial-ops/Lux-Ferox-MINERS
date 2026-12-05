import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from autonomia_collectiva.engine import (run,compare,validate,actual_cost,CollectivaWorld,POLICIES,COSTS)
from noosphera.engine import catalog
P={'policy':'adaptive','seed':42,'budget':40,'rounds':10,'outage':True}
class CollectivaTests(unittest.TestCase):
    def test_validation(self):
        for k,v in [('policy','unknown'),('seed',-1),('rounds',25),('budget',True),('outage',1)]:
            with self.subTest(k=k),self.assertRaises(ValueError): validate({**P,k:v})
    def test_closed_request(self):
        with self.assertRaises(ValueError): validate({**P,'jobs':[]})
    def test_costs(self):
        for t in catalog():
            for w in range(4): self.assertEqual(actual_cost(w,t),COSTS[w][t['niche']]+int(t['level']=='fine'))
    def test_budget(self):
        for policy in POLICIES:
            r=run({**P,'policy':policy}); self.assertLessEqual(r['metrics']['spent'],40); self.assertEqual(r['metrics']['spent'],sum(c['cost'] for h in r['history'] for c in h['claims']))
    def test_unique(self):
        r=run(P); a=[c['task'] for h in r['history'] for c in h['claims']]; self.assertEqual(len(a),len(set(a))); self.assertEqual(len(a),r['metrics']['solver_calls'])
    def test_outage(self):
        r=run(P); self.assertTrue(all(0 not in h['active'] for h in r['history'] if 3<=h['round']<=5)); self.assertTrue(all(c['worker'] in h['active'] for h in r['history'] for c in h['claims']))
    def test_no_outage(self):
        self.assertTrue(all(len(h['active'])==4 for h in run({**P,'outage':False})['history']))
    def test_dependencies(self):
        r=run(P); t={x['id']:x for x in catalog()}; seen=set()
        for h in r['history']:
            for c in h['claims']: self.assertTrue(t[c['task']]['parent'] is None or t[c['task']]['parent'] in seen)
            seen.update(c['task'] for c in h['claims'])
    def test_observed_costs(self):
        r=run(P); self.assertEqual(sum(len(s) for w in r['cost_samples'] for s in w.values()),r['metrics']['solver_calls'])
        for i,w in enumerate(r['cost_samples']):
            for niche,samples in w.items(): self.assertTrue(all(s==COSTS[i][niche] for s in samples))
    def test_real_checks(self):
        r=run(P); self.assertGreater(r['metrics']['fine_resolved'],0); self.assertTrue(all(o['check_passed'] and not o['physical_validation'] for o in r['observations'].values())); self.assertTrue(all(o['mesh_delta'] is None or o['mesh_delta']<1e-8 for o in r['observations'].values()))
    def test_failure_retained(self):
        with patch('autonomia_collectiva.engine.execute',side_effect=RuntimeError('test')): r=run({**P,'budget':8})
        self.assertGreater(r['metrics']['failed_checks'],0); self.assertEqual(r['metrics']['resolved'],0); self.assertEqual(len(r['residues']),24)
    def test_replay(self): self.assertEqual(run(P),run(P))
    def test_comparison(self):
        r=compare({**P,'budget':5},[0,1]); self.assertEqual(len(r['rows']),16); self.assertEqual(len(r['means']),8)
    def test_bad_seeds(self):
        with self.assertRaises(ValueError): compare(P,[1,1])
    def test_persistent(self):
        with tempfile.TemporaryDirectory() as d:
            w=CollectivaWorld(Path(d)/'db'); g=w.init(); x=w.run_collectiva('main',g,P); self.assertEqual(w.inspect(x['report']),run(P)); self.assertTrue(w.run_collectiva('main',x['head'],P)['reused']); self.assertEqual(w.verify_collectiva()['collectiva_reports'],1)
    def test_branch(self):
        with tempfile.TemporaryDirectory() as d:
            w=CollectivaWorld(Path(d)/'db'); g=w.init(); w.fork('other',g); x=w.run_collectiva('main',g,P); self.assertEqual(w.head('other')[0],g); self.assertNotEqual(x['head'],g)
    def test_budget_world(self):
        with tempfile.TemporaryDirectory() as d:
            w=CollectivaWorld(Path(d)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_collectiva('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            w=CollectivaWorld(Path(d)/'db'); g=w.init(); x=w.run_collectiva('main',g,{**P,'budget':1})
            with w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',x['report']))
            with self.assertRaises(ValueError): w.verify_collectiva()
