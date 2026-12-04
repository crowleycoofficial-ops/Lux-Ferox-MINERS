import tempfile,unittest,random
from pathlib import Path
from ecogenesis.engine import EcoWorld,simulate,compare,validate,MASS
from ecogenesis.demo import demo
P={'initial_g':1000,'energy_units':100,'ticks':12,'production_capacity':2,'recovery_capacity':3,'circular':True}
class EcoTests(unittest.TestCase):
    def test_linear(self):
        r=simulate({**P,'circular':False}); self.assertEqual(r['final']['product'],800); self.assertEqual(r['final']['scrap'],200)
    def test_circular(self):
        r=simulate(P); self.assertEqual(r['final']['product'],880); self.assertEqual(r['metrics']['reused_g'],120); self.assertEqual(r['final']['residue'],55)
    def test_comparison(self):
        d=compare(P)['delta']; self.assertEqual(d['product_g'],80); self.assertEqual(d['energy_spent_units'],26)
    def test_lag(self):
        r=simulate(P)['history']; self.assertEqual(r[0]['recovery_batches'],0); self.assertEqual(r[1]['reused_g'],0); self.assertGreater(r[2]['reused_g'],0)
    def test_energy_zero(self):
        r=simulate({**P,'energy_units':0}); self.assertEqual(r['metrics']['product_g'],0)
    def test_energy_priority(self):
        r=simulate({**P,'energy_units':16}); self.assertEqual(r['metrics']['production_batches'],4); self.assertEqual(r['metrics']['recovery_batches'],0)
    def test_capacity_zero(self):
        r=simulate({**P,'recovery_capacity':0}); self.assertEqual(r['final'],simulate({**P,'circular':False})['final'])
    def test_no_mass(self):
        self.assertEqual(simulate({**P,'initial_g':0})['final']['product'],0)
    def test_bounds(self):
        for k,v in [('ticks',129),('initial_g',-1),('energy_units',True),('circular',1),('production_capacity',101)]:
            with self.subTest(k=k),self.assertRaises(ValueError): validate({**P,k:v})
    def test_unknown_key(self):
        with self.assertRaises(ValueError): validate({**P,'unexpected':1})
    def test_random_invariants(self):
        rng=random.Random(93)
        for i in range(80):
            p={**P,'initial_g':rng.randrange(5000),'energy_units':rng.randrange(300),'ticks':rng.randrange(1,30),'production_capacity':rng.randrange(6),'recovery_capacity':rng.randrange(6),'circular':bool(i%2)}
            r=simulate(p)
            for t in r['history']:
                b=t['after']; self.assertEqual(sum(b[k] for k in MASS),p['initial_g']); self.assertEqual(b['energy']+b['spent'],p['energy_units']); self.assertGreaterEqual(min(b.values()),0)
    def test_determinism(self): self.assertEqual(simulate(P),simulate(P))
    def test_no_physical_promotion(self): self.assertEqual(simulate(P)['metrics']['physical_validations'],0)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'db'; w=EcoWorld(path); g=w.init(); x=w.run_eco('main',g,P); self.assertEqual(EcoWorld(path).inspect(x['report']),simulate(P)); self.assertEqual(w.verify_eco()['eco_reports'],1)
    def test_fork_and_replay(self):
        with tempfile.TemporaryDirectory() as t:
            r=demo(t); self.assertEqual(r['integrity']['states'],3); self.assertEqual(r['replay']['cost_units'],0); self.assertTrue(r['replay']['reused']); self.assertNotEqual(r['linear_receipt']['head'],r['circular_receipt']['head'])
    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=EcoWorld(Path(t)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_eco('main',g,P)
            self.assertEqual(w.head()[0],g)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=EcoWorld(Path(t)/'db'); g=w.init(); w.run_eco('main',g,P)
            with self.assertRaises(ValueError): w.run_eco('main',g,P)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            w=EcoWorld(Path(t)/'db'); g=w.init(); r=w.run_eco('main',g,P)
            with w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',r['report']))
            with self.assertRaises(ValueError): w.verify_eco()
