import json,tempfile,unittest,random
from pathlib import Path
from materia_prima.engine import run,compare,split,MateriaWorld,COMPONENTS,BINS
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot25/request.json').read_text())
class MateriaTests(unittest.TestCase):
    def test_single(self):
        r=run({**P,'policy':'single'}); self.assertEqual(r['metrics']['correct_g'],735); self.assertEqual(r['metrics']['residue_g'],224)
    def test_recirculate(self):
        r=run(P); self.assertEqual(r['metrics']['correct_g'],851); self.assertEqual(r['metrics']['residue_g'],89)
    def test_balance(self):
        for r in compare(P)['reports'].values():
            for k in COMPONENTS: self.assertEqual(sum(r['products_g'][b][k] for b in BINS[:2])+r['residue_g'][k],P['feed_g'][k])
    def test_pass_balance(self):
        for h in run(P)['history']:
            for k in COMPONENTS: self.assertEqual(sum(h['outputs_g'][b][k] for b in BINS),h['input_g'][k])
    def test_residue_feed(self):
        a,b=run(P)['history']; self.assertEqual(a['outputs_g']['residue'],b['input_g'])
    def test_purity_tradeoff(self):
        a,b=compare(P)['reports'].values()
        for k in ('paper','glass'):
            self.assertGreater(b['quality'][k]['recovery']['approx'],a['quality'][k]['recovery']['approx']); self.assertLess(b['quality'][k]['purity']['approx'],a['quality'][k]['purity']['approx'])
    def test_energy(self):
        r=run(P); m=r['metrics']; self.assertEqual(m['sorting_electric_J'],14688); self.assertEqual(m['heat_demand_J'],48960); self.assertEqual(m['heat_recovered_J'],48960); self.assertEqual(r['heat_report']['metrics']['balance_J'],0)
    def test_cold_source(self):
        r=run({**P,'heat':{**P['heat'],'source_K':300}}); self.assertEqual(r['metrics']['heat_electric_J'],48960); self.assertEqual(r['metrics']['total_electric_J'],63648)
    def test_unmet_heat(self):
        r=run({**P,'heat':{**P['heat'],'source_K':300,'electricity_limit_J':0}}); self.assertFalse(r['plan_resource_feasible']); self.assertIn('auxiliary_heat_unmet',[x['kind'] for x in r['residues']]); self.assertEqual(r['metrics']['heat_unmet_J'],48960)
    def test_budget(self):
        r=run({**P,'sorting_budget_J':12000}); self.assertFalse(r['plan_resource_feasible']); self.assertEqual(r['metrics']['planned_passes'],1); self.assertEqual(r['metrics']['residue_g'],224)
    def test_no_pass(self):
        r=run({**P,'sorting_budget_J':0}); self.assertFalse(r['plan_resource_feasible']); self.assertEqual(r['residue_g'],P['feed_g']); self.assertEqual(r['metrics']['heat_demand_J'],0)
    def test_empty_component(self):
        r=run({**P,'feed_g':{'paper':0,'glass':0,'other':1}}); self.assertIsNone(r['quality']['paper']['purity']); self.assertIsNone(r['quality']['paper']['recovery'])
    def test_rounding(self):
        out=split({'paper':1,'glass':1,'other':1},P['routing_permille']); self.assertEqual(out['residue'],{'paper':1,'glass':1,'other':1})
    def test_invalid(self):
        for q in ({'policy':'x'},{'feed_g':{'paper':-1,'glass':1,'other':0}},{'sorting_J_per_g':True},{'routing_permille':{**P['routing_permille'],'paper':{'paper_bin':900,'glass_bin':200}}},{'heat':{**P['heat'],'demand_J':[1,0]}},{'extra':0}):
            with self.assertRaises(ValueError): run({**P,**q})
    def test_random(self):
        rng=random.Random(25)
        for _ in range(100):
            routing={}
            for k in COMPONENTS:
                x=rng.randrange(1001); routing[k]={'paper_bin':x,'glass_bin':rng.randrange(1001-x)}
            p={**P,'policy':rng.choice(('single','recirculate')),'feed_g':{k:rng.randrange(1,1000) for k in COMPONENTS},'routing_permille':routing,'sorting_budget_J':rng.randrange(50000),'heat':{**P['heat'],'source_K':rng.randrange(293,371),'electricity_limit_J':rng.randrange(100000)}}
            r=run(p); m=r['metrics']; self.assertEqual(m['initial_g'],m['sorted_bins_g']+m['residue_g']); self.assertTrue(all(v==0 for v in m['component_balance_g'].values())); self.assertLessEqual(m['sorting_electric_J'],p['sorting_budget_J']); self.assertEqual(r['heat_report']['metrics']['balance_J'],0)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            w=MateriaWorld(Path(t)/'db'); g=w.init(100); w.fork('other',g); a=w.run_materia('main',g,P); b=w.run_materia('other',g,{**P,'policy':'single'}); self.assertNotEqual(a['head'],b['head']); self.assertEqual(w.verify_materia()['materia_reports'],2); self.assertTrue(w.run_materia('main',a['head'],P)['reused'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=MateriaWorld(Path(t)/'db'); g=w.init(100); w.run_materia('main',g,P)
            with self.assertRaises(ValueError): w.run_materia('main',g,P)
    def test_computational_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=MateriaWorld(Path(t)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_materia('main',g,P)
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
