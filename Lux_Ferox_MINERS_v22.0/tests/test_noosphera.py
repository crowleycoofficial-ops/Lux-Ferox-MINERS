import unittest,tempfile
from pathlib import Path
from noosphera.engine import run,compare,validate,catalog,NooWorld,POLICIES
P={'policy':'stigmergic','seed':42,'budget':24,'rounds':12,'workers':4}
class NooTests(unittest.TestCase):
    def test_catalog(self):
        c=catalog(); self.assertEqual(len(c),24); self.assertEqual(len({t['id'] for t in c}),24)
        self.assertEqual(sum(t['parent'] is not None for t in c),12)
    def test_validation(self):
        for k,v in [('workers',9),('budget',0),('rounds',49),('seed',-1),('policy','external'),('budget',True)]:
            with self.subTest(k=k),self.assertRaises(ValueError): validate({**P,k:v})
    def test_extra_key(self):
        with self.assertRaises(ValueError): validate({**P,'code':'x'})
    def test_central(self):
        m=run({**P,'policy':'central'})['metrics']; self.assertEqual(m['resolved'],24); self.assertEqual(m['collisions'],0)
    def test_claim(self):
        m=run({**P,'policy':'stigmergic_claim'})['metrics']; self.assertEqual(m['resolved'],24); self.assertEqual(m['collisions'],0)
    def test_collision(self):
        m=run(P)['metrics']; self.assertGreater(m['collisions'],0); self.assertEqual(m['attempts'],m['solver_calls']+m['collisions'])
    def test_same_budget(self):
        for policy in POLICIES:
            with self.subTest(policy=policy): self.assertLessEqual(run({**P,'policy':policy})['metrics']['attempts'],24)
    def test_dependencies(self):
        seen=set(); tasks={t['id']:t for t in catalog()}
        for h in run(P)['history']:
            for k in h['executed']: self.assertTrue(tasks[k]['parent'] is None or tasks[k]['parent'] in seen)
            seen.update(h['executed'])
    def test_no_redundant_solves(self):
        r=run(P); a=[k for h in r['history'] for k in h['executed']]; self.assertEqual(len(a),len(set(a)))
    def test_decay(self):
        r=run({**P,'budget':1}); h=r['history'][0]; unused=next(k for k in h['ready'] if k not in h['executed']); self.assertEqual(h['intensity_after'][unused],85)
    def test_reinforce(self):
        h=run({**P,'budget':1})['history'][0]; k=h['executed'][0].replace('-coarse','-fine'); self.assertEqual(h['intensity_after'][k],290)
    def test_memory_separate(self):
        r=run(P); self.assertTrue(all(r['history'][-1]['intensity_after'][k]==0 for k in r['observations'])); self.assertTrue(all(v['check_passed'] for v in r['observations'].values()))
    def test_mesh_comparison(self):
        r=run({**P,'policy':'central'}); self.assertEqual(sum(v['mesh_delta'] is not None for v in r['observations'].values()),12); self.assertTrue(all(v['mesh_delta'] is None or v['mesh_delta']<1e-8 for v in r['observations'].values()))
    def test_residues(self):
        r=run({**P,'budget':1}); self.assertEqual(len(r['residues']),23); self.assertEqual(r['metrics']['physical_validations'],0)
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_paired(self):
        r=compare({**P,'budget':4},[0,1]); self.assertEqual(len(r['rows']),8); self.assertEqual(set(r['mean']),set(POLICIES))
    def test_seed_duplicates(self):
        with self.assertRaises(ValueError): compare(P,[1,1])
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            w=NooWorld(Path(d)/'db'); g=w.init(); x=w.run_noo('main',g,P); self.assertEqual(w.inspect(x['report']),run(P)); self.assertTrue(w.run_noo('main',x['head'],P)['reused']); self.assertEqual(w.verify_noo()['noo_reports'],1)
    def test_branch_independence(self):
        with tempfile.TemporaryDirectory() as d:
            w=NooWorld(Path(d)/'db'); g=w.init(); w.fork('other',g); x=w.run_noo('main',g,{**P,'budget':1}); self.assertNotEqual(x['head'],g); self.assertEqual(w.head('other')[0],g)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=NooWorld(Path(d)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_noo('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=NooWorld(Path(d)/'db'); g=w.init(); w.run_noo('main',g,{**P,'budget':1})
            with self.assertRaises(ValueError): w.run_noo('main',g,P)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            w=NooWorld(Path(d)/'db'); g=w.init(); x=w.run_noo('main',g,{**P,'budget':1})
            with w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',x['report']))
            with self.assertRaises(ValueError): w.verify_noo()
