import copy,json,tempfile,unittest,random
from pathlib import Path
from unittest.mock import patch
from reticulum import engine as r
from reticulum.demo import demo
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot30/request.json').read_text())

class ReticulumTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.c=r.sym.organum.compute.Cache(self.root/'c.db'); self.w=r.ReticulumWorld(self.root/'w.db'); self.g=self.w.init(2000)
    def report(self,top='buffered',scenario='normal'):
        return r.run({**P,'topology':top,'scenario':scenario},self.c)['report']
    def test_isolated(self): self.assertEqual(self.report('isolated')['metrics']['backup_J'],78960)
    def test_direct(self): self.assertEqual(self.report('direct')['metrics']['backup_J'],26960)
    def test_buffered(self): self.assertEqual(self.report()['metrics']['backup_J'],0)
    def test_two_services(self):
        a=self.report()['windows']; self.assertEqual([x['demand_J']['service_a'] for x in a],[40000,8960]); self.assertEqual([x['demand_J']['service_b'] for x in a],[12000,18000])
    def test_store_balance(self):
        a=self.report(); self.assertEqual(a['metrics']['final_store_J'],2440); self.assertEqual(a['metrics']['storage_loss_J'],600)
    def test_transfer_loss(self): self.assertEqual(self.report()['metrics']['transfer_loss_J'],4608)
    def test_outage(self):
        a=self.report(scenario='buffer_outage'); self.assertEqual(a['metrics']['backup_J'],26960); self.assertEqual(a['metrics']['final_store_J'],29400); self.assertFalse(a['windows'][1]['buffer_online'])
    def test_limited_backup(self):
        self.assertEqual(self.report('direct','limited_backup')['metrics']['unmet_J'],16960); self.assertFalse(self.report('isolated','limited_backup')['resource_feasible']); self.assertTrue(self.report('buffered','limited_backup')['resource_feasible'])
    def test_all_balances(self):
        for t in r.TOPOLOGIES:
            for s in r.SCENARIOS:
                a=self.report(t,s); self.assertLess(abs(a['metrics']['global_thermal_balance_J']),1e-6)
                for w in a['windows']: self.assertEqual(w['boundary_balance_J'],0); self.assertTrue(all(v==0 for v in w['node_balance_J'].values()))
    def test_clock(self): self.assertEqual([(x['start_s'],x['end_s']) for x in self.report()['windows']],[(0,3600),(3600,7200)])
    def test_invalid_variants(self):
        for q in ({**P,'topology':'arbitrary'},{**P,'scenario':'arbitrary'}):
            with self.assertRaises(ValueError): r.validate(q)
    def test_wrong_upstream_policy(self):
        q=copy.deepcopy(P); q['symbiosis']['organum']['material']['heat']['policy']='direct'
        with self.assertRaises(ValueError): r.validate(q)
    def test_incompatible_temperature(self):
        q=copy.deepcopy(P); q['symbiosis']['organum']['material']['heat']['reference_K']=280
        with self.assertRaises(ValueError): r.validate(q)
    def test_warm_cache(self):
        self.report('isolated')
        with patch.object(r.sym.organum.compute,'_solve',side_effect=AssertionError('unexpected solve')): self.report()
    def test_budget_not_baseline(self):
        q=copy.deepcopy(P); q['symbiosis']['organum']['electric_budget_J']=6060000
        self.assertTrue(r.run(q,self.c)['report']['resource_feasible']); self.assertFalse(r.run({**q,'topology':'isolated'},self.c)['report']['resource_feasible'])
    def test_random_profiles(self):
        rng=random.Random(30); t=r.sym.organum.thermal.run(P['symbiosis']['organum']['thermal'])
        for _ in range(50):
            q=copy.deepcopy(P); q['topology']=rng.choice(r.TOPOLOGIES); q['scenario']=rng.choice(r.SCENARIOS); q['symbiosis']['collection_permille']=[rng.randrange(1001),rng.randrange(1001)]
            a,_=r.assemble(q,t); self.assertLess(abs(a['metrics']['global_thermal_balance_J']),1e-6); self.assertEqual(a['metrics']['boundary_balance_J'],0)
            self.assertTrue(all(v==0 for w in a['windows'] for v in w['node_balance_J'].values()))
    def test_persistence(self):
        a=self.w.run_reticulum('main',self.g,P,self.c); self.assertEqual(r.ReticulumWorld(self.root/'w.db').verify_reticulum()['reticulum_reports'],1); self.assertTrue(self.w.run_reticulum('main',a['head'],P,self.c)['reused'])
    def test_tamper(self):
        a=self.w.run_reticulum('main',self.g,P,self.c); key=self.w.inspect(a['report'])['nodes']['thermal']
        with self.w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',key))
        with self.assertRaises(ValueError): self.w.verify_reticulum()
    def test_stale(self):
        self.w.run_reticulum('main',self.g,P,self.c)
        with self.assertRaises(ValueError): self.w.run_reticulum('main',self.g,P,self.c)
    def test_demo(self):
        a=demo(self.root/'demo'); self.assertEqual(a['integrity']['reticulum_reports'],9); self.assertEqual(sum(v['receipt']['compute_receipt']['solver_calls'] for v in a['variants'].values()),1); self.assertEqual(a['comparison']['normal']['nondominated'],['direct','buffered']); self.assertEqual(a['comparison']['buffer_outage']['nondominated'],['direct'])
