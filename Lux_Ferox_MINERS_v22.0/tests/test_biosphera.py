import unittest,tempfile,random
from pathlib import Path
from biosphera.engine import BioWorld,simulate,compare,validate,MASS
from biosphera.demo import demo
P={'nutrient':240,'producer':30,'recycler':20,'detritus':30,'energy':600,'ticks':24,'producer_cap':24,'recycler_cap':12,'recovery_cap':18,'recycle':True,'shock_tick':10,'shock_percent':50}
class BioTests(unittest.TestCase):
    def test_control(self):
        r=simulate({**P,'recycle':False}); self.assertEqual(r['metrics']['recovered'],0); self.assertEqual(r['final']['producer'],22)
    def test_circular(self):
        r=simulate(P); self.assertEqual(r['metrics']['recovered'],123); self.assertEqual(r['final']['producer'],51)
    def test_tradeoff(self):
        d=compare(P)['delta']; self.assertGreater(d['living_token_ticks'],0); self.assertLess(d['final_living'],0); self.assertGreater(d['energy_spent'],0)
    def test_no_energy(self):
        r=simulate({**P,'energy':0}); self.assertEqual(r['metrics']['producer_births']+r['metrics']['recycler_births']+r['metrics']['recovered'],0)
    def test_no_recycler(self):
        p={**P,'recycler':0}; self.assertEqual(simulate(p)['metrics']['recovered'],0); self.assertEqual(simulate(p)['final'],simulate({**p,'recycle':False})['final'])
    def test_no_spontaneous_population(self):
        r=simulate({**P,'producer':0,'recycler':0}); self.assertEqual(r['metrics']['final_living'],0); self.assertEqual(len([v for v in r['residues'] if v['kind']=='guild_extinction']),2)
    def test_lag(self):
        r=simulate({**P,'nutrient':0,'detritus':0}); self.assertEqual(r['history'][0]['events']['recovered'],0); self.assertEqual(r['history'][0]['events']['producer_births'],0)
    def test_shock(self):
        r=simulate(P); self.assertGreater(r['history'][9]['events']['shock_loss'],0); self.assertEqual(sum(v['events']['shock_loss'] for i,v in enumerate(r['history']) if i!=9),0)
    def test_total_shock(self):
        r=simulate({**P,'shock_percent':100}); self.assertEqual(r['metrics']['final_living'],0); self.assertEqual(r['history'][9]['after']['producer']+r['history'][9]['after']['recycler'],0)
    def test_capacity_zero(self):
        self.assertEqual(compare({**P,'recovery_cap':0})['delta']['living_token_ticks'],0)
    def test_validation(self):
        for k,v in [('ticks',129),('nutrient',-1),('energy',True),('recycle',1),('shock_tick',25),('shock_percent',101),('producer_cap',1001)]:
            with self.subTest(k=k),self.assertRaises(ValueError): validate({**P,k:v})
    def test_unknown_key(self):
        with self.assertRaises(ValueError): validate({**P,'bad':0})
    def test_random_invariants(self):
        rng=random.Random(32)
        for i in range(100):
            p={**P,**{k:rng.randrange(100) for k in MASS},'energy':rng.randrange(500),'ticks':rng.randrange(1,30),'shock_tick':0,'recycle':bool(i%2),'producer_cap':rng.randrange(30),'recycler_cap':rng.randrange(30),'recovery_cap':rng.randrange(30)}
            p['shock_tick']=rng.randrange(p['ticks']+1); p['shock_percent']=rng.randrange(101)
            for h in simulate(p)['history']:
                b=h['after']; self.assertEqual(sum(b[k] for k in MASS),sum(p[k] for k in MASS)); self.assertEqual(b['energy']+b['spent'],p['energy']); self.assertGreaterEqual(min(b.values()),0)
    def test_determinism(self): self.assertEqual(simulate(P),simulate(P))
    def test_no_physical_promotion(self): self.assertEqual(simulate(P)['metrics']['physical_validations'],0)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'db'; w=BioWorld(path); g=w.init(); x=w.run_bio('main',g,P); self.assertEqual(BioWorld(path).inspect(x['report']),simulate(P)); self.assertEqual(w.verify_bio()['bio_reports'],1)
    def test_demo(self):
        with tempfile.TemporaryDirectory() as t:
            r=demo(t); self.assertEqual(r['integrity']['bio_reports'],5); self.assertEqual(r['integrity']['states'],6); self.assertTrue(r['replay']['reused']); self.assertEqual(r['replay']['cost_units'],0)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=BioWorld(Path(t)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_bio('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=BioWorld(Path(t)/'db'); g=w.init(); w.run_bio('main',g,P)
            with self.assertRaises(ValueError): w.run_bio('main',g,P)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            w=BioWorld(Path(t)/'db'); g=w.init(); r=w.run_bio('main',g,P)
            with w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',r['report']))
            with self.assertRaises(ValueError): w.verify_bio()
