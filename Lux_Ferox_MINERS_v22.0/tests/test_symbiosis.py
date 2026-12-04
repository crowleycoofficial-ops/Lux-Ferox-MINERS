import copy,json,tempfile,unittest,random
from pathlib import Path
from unittest.mock import patch
from symbiosis import engine as s
from symbiosis.demo import demo
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot29/request.json').read_text())

class SymbiosisTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.c=s.organum.compute.Cache(self.root/'c.db'); self.w=s.SymbiosisWorld(self.root/'w.db'); self.g=self.w.init(2000)
    def p(self,mode='storage'):
        p=copy.deepcopy(P); p['organum']['material']['heat']['policy']=mode; return p
    def run_report(self,p=None): return s.run(p if p is not None else self.p(),self.c)['report']
    def test_clock(self):
        a=self.run_report()['windows']; self.assertEqual([(x['start_s'],x['end_s']) for x in a],[(0,3600),(3600,7200)])
    def test_bad_clock(self):
        p=self.p(); p['organum']['thermal']['steps']=121
        with self.assertRaises(ValueError): s.validate(p)
    def test_external_source_rejected(self):
        p=self.p(); p['organum']['material']['heat']['source_J']=[1,0]
        with self.assertRaises(ValueError): s.validate(p)
    def test_temperature_order(self):
        p=self.p(); p['organum']['material']['heat']['source_K']=283
        with self.assertRaises(ValueError): s.validate(p)
    def test_fraction_bounds(self):
        for v in [-1,1001,True]:
            with self.assertRaises(ValueError): s.validate({**P,'collection_permille':[v,0]})
    def test_baseline(self): self.assertEqual(self.run_report(self.p('baseline'))['metrics']['auxiliary_electric_J'],48960)
    def test_direct(self): self.assertEqual(self.run_report(self.p('direct'))['metrics']['auxiliary_electric_J'],8960)
    def test_storage(self):
        r=self.run_report(); self.assertEqual(r['metrics']['auxiliary_electric_J'],0); self.assertEqual(r['metrics']['recovered_J'],48960); self.assertEqual(r['metrics']['final_storage_J'],10640)
    def test_no_collection(self): self.assertEqual(self.run_report({**P,'collection_permille':[0,0]})['metrics']['auxiliary_electric_J'],48960)
    def test_temperature_eligibility(self):
        p=self.p(); p['organum']['material']['heat']['source_K']=330
        self.assertEqual(self.run_report(p)['metrics']['offered_J'],0)
    def test_global_balance(self):
        for mode in s.POLICIES:
            r=self.run_report(self.p(mode)); self.assertLess(abs(r['metrics']['thermal_balance_J']),1e-6); self.assertEqual(r['metrics']['auxiliary_balance_J'],0)
    def test_no_double_count(self):
        r=self.run_report(); e=r['flux']['energy']; self.assertEqual(r['metrics']['total_electric_J'],e['sorting_electric']+e['auxiliary_electric']+e['greenhouse_ideal_electric'])
    def test_material_unchanged(self):
        for mode in s.POLICIES: self.assertEqual(self.run_report(self.p(mode))['metrics']['correct_g'],851)
    def test_random_profiles(self):
        rng=random.Random(29); t=s.organum.thermal.run(P['organum']['thermal'])
        for _ in range(50):
            p=self.p(rng.choice(s.POLICIES)); p['collection_permille']=[rng.randrange(1001),rng.randrange(1001)]; p['organum']['material']['heat']['loss_permille']=rng.randrange(1001)
            r,_=s.assemble(p,t); self.assertLess(abs(r['metrics']['thermal_balance_J']),1e-6)
            for w in r['windows']: self.assertLessEqual(w['offered_J'],w['eligible_outward_J']); self.assertEqual(w['port_balance_J'],0)
    def test_warm_cache(self):
        self.run_report(self.p('baseline'))
        with patch.object(s.organum.compute,'_solve',side_effect=AssertionError('unexpected solve')): self.run_report()
    def test_shortfall(self):
        p=self.p(); p['organum']['electric_budget_J']=0; r=self.run_report(p); self.assertFalse(r['plan_resource_feasible']); self.assertTrue(r['check_passed'])
    def test_persistence(self):
        a=self.w.run_symbiosis('main',self.g,P,self.c); w=s.SymbiosisWorld(self.root/'w.db'); self.assertEqual(w.verify_symbiosis()['symbiosis_reports'],1); self.assertEqual(w.inspect(a['report'])['schema'],'symbiosis.report.v1')
        self.assertTrue(w.run_symbiosis('main',a['head'],P,self.c)['reused'])
    def test_tamper(self):
        a=self.w.run_symbiosis('main',self.g,P,self.c); key=self.w.inspect(a['report'])['nodes']['thermal']
        with self.w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',key))
        with self.assertRaises(ValueError): self.w.verify_symbiosis()
    def test_stale(self):
        self.w.run_symbiosis('main',self.g,P,self.c)
        with self.assertRaises(ValueError): self.w.run_symbiosis('main',self.g,P,self.c)
    def test_demo(self):
        d=demo(self.root/'demo'); self.assertEqual(d['integrity']['symbiosis_reports'],5); self.assertEqual(d['integrity']['symbiosis_distinct_thermal_replays'],1); self.assertEqual(sum(v['receipt']['compute_receipt']['solver_calls'] for v in d['variants'].values()),1)
