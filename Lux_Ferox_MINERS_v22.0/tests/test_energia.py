import json, tempfile, unittest, random
from fractions import Fraction
from pathlib import Path
from energia.engine import run,compare,factor,EnergiaWorld,POLICIES
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot24/request.json').read_text())
class EnergiaTests(unittest.TestCase):
    def test_baseline(self):
        m=run({**P,'policy':'baseline'})['metrics']; self.assertEqual(m['electric_J'],23400000); self.assertEqual(m['rejected_J'],25200000)
    def test_direct(self):
        m=run({**P,'policy':'direct'})['metrics']; self.assertEqual(m['direct_J'],9000000); self.assertEqual(m['electric_J'],14400000)
    def test_storage(self):
        m=run(P)['metrics']; self.assertEqual(m['electric_J'],7551417); self.assertEqual(m['discharge_J'],6848583); self.assertEqual(m['storage_loss_J'],603417)
    def test_compare(self): self.assertEqual(set(compare(P)['reports']),set(POLICIES))
    def test_balance(self):
        for p in compare(P)['reports'].values():
            self.assertTrue(p['check_passed']); self.assertEqual(p['metrics']['balance_J'],0); self.assertTrue(all(x['balance_J']==0 for x in p['history']))
    def test_exact_exergy(self):
        for r in compare(P)['reports'].values():
            m=r['metrics']; x=m['exergy_destroyed']; expected=m['source_J']*Fraction(40,333)+m['electric_J']-(m['delivered_J']+m['final_storage_J'])*Fraction(20,313)
            self.assertEqual(Fraction(x['numerator'],x['denominator']),expected)
    def test_factor(self): self.assertEqual(factor(313,293),Fraction(20,313)); self.assertEqual(factor(293,293),0)
    def test_cold_source(self):
        for t in (293,303,313):
            m=run({**P,'source_K':t})['metrics']; self.assertEqual(m['charge_J'],0); self.assertEqual(m['direct_J'],0); self.assertEqual(m['electric_J'],23400000)
    def test_no_capacity(self): self.assertEqual(run({**P,'capacity_J':0})['metrics'],run({**P,'policy':'direct'})['metrics'])
    def test_zero_loss(self):
        m=run({**P,'loss_permille':0})['metrics']; self.assertEqual(m['storage_loss_J'],0); self.assertEqual(m['charge_J'],m['discharge_J']+m['final_storage_J'])
    def test_unmet(self):
        r=run({**P,'electricity_limit_J':0}); self.assertGreater(r['metrics']['unmet_J'],0); self.assertEqual(r['metrics']['demand_J'],r['metrics']['delivered_J']+r['metrics']['unmet_J']); self.assertIn('unmet_J',[x['kind'] for x in r['residues']])
    def test_initial_storage(self):
        m=run({**P,'initial_J':1000000})['metrics']; self.assertEqual(m['initial_storage_J'],1000000); self.assertEqual(m['balance_J'],0)
        with self.assertRaises(ValueError): compare({**P,'initial_J':1})
    def test_recovery_limit(self): self.assertEqual(run({**P,'recovery_limit_J':0})['metrics']['electric_J'],23400000)
    def test_invalid(self):
        for q in ({'policy':'x'},{'source_J':[]},{'demand_J':[1]},{'source_K':280},{'demand_K':293},{'loss_permille':1001},{'initial_J':7200001},{'step_seconds':True},{'source_J':[float('nan')]*8},{'extra':0}):
            with self.assertRaises(ValueError): run({**P,**q})
    def test_random(self):
        rng=random.Random(24)
        for _ in range(100):
            p={**P,'policy':rng.choice(POLICIES),'source_J':[rng.randrange(10000) for _ in range(12)],'demand_J':[rng.randrange(10000) for _ in range(12)],'capacity_J':rng.randrange(10000),'loss_permille':rng.randrange(1001),'source_K':rng.randrange(293,371),'electricity_limit_J':rng.randrange(10000),'recovery_limit_J':rng.randrange(10000)}
            r=run(p); self.assertTrue(r['check_passed']); self.assertTrue(all(0<=h['storage_J']<=p['capacity_J'] and h['exergy_destroyed']['numerator']>=0 and h['delivered_J']+h['unmet_J']==h['demand_J'] and h['direct_J']+h['charge_J']<=p['recovery_limit_J'] for h in r['history']))
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            w=EnergiaWorld(Path(t)/'db'); g=w.init(1000); w.fork('other',g); a=w.run_energia('main',g,P); b=w.run_energia('other',g,{**P,'policy':'direct'}); self.assertNotEqual(a['head'],b['head']); self.assertEqual(w.verify_energia()['energia_reports'],2); self.assertTrue(w.run_energia('main',a['head'],P)['reused'])
    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=EnergiaWorld(Path(t)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_energia('main',g,P)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=EnergiaWorld(Path(t)/'db'); g=w.init(1000); w.run_energia('main',g,P)
            with self.assertRaises(ValueError): w.run_energia('main',g,P)
