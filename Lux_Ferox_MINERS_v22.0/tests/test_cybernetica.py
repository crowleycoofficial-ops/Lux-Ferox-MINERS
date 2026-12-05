import json, tempfile, unittest, random, math
from pathlib import Path
from cybernetica.engine import run, compare, transition, CyberWorld, POLICIES
from scipy.integrate import solve_ivp
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot23/request.json').read_text())
class CyberTests(unittest.TestCase):
    def test_equilibrium(self):
        t,l,r=transition(20,12,640,120000,80,60); self.assertAlmostEqual(t,20); self.assertAlmostEqual(l,38400); self.assertAlmostEqual(r,0)
    def test_independent_integrator(self):
        for t,ta,u in [(20,5,0),(20,12,1800),(5,30,0)]:
            end,loss,res=transition(t,ta,u,120000,80,60)
            sol=solve_ivp(lambda _,y:[(u-80*(y[0]-ta))/120000,80*(y[0]-ta)],(0,60),[t,0],rtol=1e-11,atol=1e-12)
            self.assertTrue(sol.success); self.assertAlmostEqual(end,sol.y[0,-1],places=8); self.assertAlmostEqual(loss,sol.y[1,-1],places=5)
    def test_comparison(self):
        r=compare(P)['reports']; self.assertEqual(set(r),set(POLICIES)); self.assertEqual(r['thermostat']['metrics']['within_1K_samples'],177)
    def test_balance(self):
        for x in POLICIES:
            r=run({**P,'policy':x}); self.assertTrue(r['check_passed']); self.assertLess(r['metrics']['max_balance_J'],1e-7)
    def test_power_bounds(self):
        for x in POLICIES:
            r=run({**P,'policy':x,'power_limit':100}); self.assertTrue(all(0<=h['power_W']<=100 for h in r['history']))
    def test_no_shock(self):
        r=run({**P,'policy':'constant','shock_start':0,'shock_end':0}); self.assertEqual(r['metrics']['mean_abs_error_K'],0)
    def test_shock_window(self):
        r=run(P); self.assertEqual(sum(h['ambient_C']==P['cold_ambient'] for h in r['history']),60)
    def test_energy_units(self):
        r=run(P); self.assertAlmostEqual(r['metrics']['input_J'],r['metrics']['input_kWh']*3.6e6)
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_invalid_params(self):
        for q in ({'capacity':0},{'steps':721},{'step_seconds':float('nan')},{'policy':'unknown'},{'shock_start':121},{'extra':1},{'steps':True}):
            with self.assertRaises(ValueError): run({**P,**q})
    def test_random_balance(self):
        rng=random.Random(23)
        for _ in range(50):
            q={**P,'policy':rng.choice(POLICIES),'capacity':rng.uniform(10000,1e7),'conductance':rng.uniform(1,500),'power_limit':rng.uniform(1,5000),'step_seconds':rng.uniform(1,600)}
            r=run(q); self.assertTrue(r['check_passed']); self.assertTrue(all(math.isfinite(h['temperature_C']) for h in r['history']))
    def test_residues(self):
        r=run({**P,'policy':'constant'}); self.assertEqual(r['residues'][0]['samples'],103); self.assertEqual(r['physical_validations'],0)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            w=CyberWorld(Path(t)/'db'); g=w.init(1000); w.fork('other',g); a=w.run_cyber('main',g,P); b=w.run_cyber('other',g,{**P,'policy':'constant'}); self.assertNotEqual(a['head'],b['head']); self.assertEqual(w.verify_cyber()['cyber_reports'],2); self.assertTrue(w.run_cyber('main',a['head'],P)['reused'])
    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=CyberWorld(Path(t)/'db'); g=w.init(10)
            with self.assertRaises(ValueError): w.run_cyber('main',g,P)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=CyberWorld(Path(t)/'db'); g=w.init(1000); w.run_cyber('main',g,P)
            with self.assertRaises(ValueError): w.run_cyber('main',g,P)
