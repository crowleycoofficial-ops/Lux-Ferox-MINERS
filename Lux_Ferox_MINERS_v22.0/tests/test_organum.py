import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from organum import engine as o
from organum.demo import demo
from informatio import engine as info

P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot28/request.json').read_text())

class OrganumTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.cache=o.compute.Cache(self.root/'cache.db'); self.w=o.OrganumWorld(self.root/'world.db'); self.g=self.w.init(2000)
    def run_bundle(self,p=P): return o.run(p,self.cache)
    def test_exact_matter(self):
        f=self.run_bundle()['report']['flux']['matter']; self.assertEqual(f['initial'],f['sorted']+f['residual']); self.assertEqual(set(f['balance_by_component'].values()),{0})
    def test_heat_balance(self):
        f=self.run_bundle()['report']['flux']['energy']; self.assertEqual(f['auxiliary_heat_balance'],0); self.assertLess(abs(f['greenhouse_heat_balance']),1e-6)
    def test_no_double_count(self):
        p={**P,'material':{**P['material'],'heat':{**P['material']['heat'],'source_K':300}}}; f=self.run_bundle(p)['report']['flux']['energy']; self.assertEqual(f['auxiliary_electric'],48960); self.assertAlmostEqual(f['total_electric'],f['sorting_electric']+f['auxiliary_electric']+f['greenhouse_ideal_electric'])
    def test_one_call(self):
        with patch.object(o.compute,'_solve',wraps=o.compute._solve) as solve:
            with patch.object(info,'thermal_run',side_effect=AssertionError('unexpected extra solve')):
                r=self.run_bundle(); self.assertEqual(solve.call_count,1); self.assertEqual(r['compute_receipt']['batch_duplicates_avoided'],3)
    def test_warm_no_call(self):
        a=self.run_bundle();
        with patch.object(o.compute,'_solve',side_effect=AssertionError('unexpected solve')):
            b=self.run_bundle(); self.assertEqual(a['report'],b['report']); self.assertEqual(b['compute_receipt']['solver_calls'],0)
    def test_codec_parity(self):
        b=self.run_bundle()
        for mode in P['codecs']: self.assertEqual(b['objects']['info:'+mode],info.run(o.info_params(P,mode)))
    def test_shared_source(self):
        r=self.run_bundle()['report']; self.assertEqual(r['flux']['information']['independent_observation_sets'],1); self.assertEqual(len([e for e in r['edges'] if e['source']=='thermal']),4)
    def test_shortfall_retained(self):
        r=self.run_bundle({**P,'electric_budget_J':0})['report']; self.assertFalse(r['plan_resource_feasible']); self.assertTrue(r['check_passed']); self.assertTrue(any(x['item']['kind']=='shared_electric_budget_shortfall' for x in r['residues']))
    def test_heat_unmet_retained(self):
        q={**P,'material':{**P['material'],'heat':{**P['material']['heat'],'source_K':300,'electricity_limit_J':0}}}; r=self.run_bundle(q)['report']; self.assertFalse(r['plan_resource_feasible']); self.assertEqual(r['flux']['energy']['auxiliary_heat_unmet'],48960)
    def test_invalid_codec(self):
        with self.assertRaises(ValueError): self.run_bundle({**P,'codecs':['raw','raw']})
    def test_invalid_budget(self):
        with self.assertRaises(ValueError): self.run_bundle({**P,'electric_budget_J':True})
    def test_upstream_mismatch(self):
        t=o.thermal.run(P['thermal']); t['parameters']['policy']='constant'
        with self.assertRaises(ValueError): info.run_from_thermal(o.info_params(P,'raw'),t)
    def test_persistence(self):
        r=self.w.run_organum('main',self.g,P,self.cache); w=o.OrganumWorld(self.root/'world.db'); self.assertEqual(w.verify_organum()['organum_reports'],1); self.assertEqual(w.inspect(r['report'])['schema'],'organum.report.v1')
    def test_branch_reuse(self):
        r=self.w.run_organum('main',self.g,P,self.cache)
        with patch.object(o.compute,'_solve',side_effect=AssertionError('unexpected solve')):
            b=self.w.run_organum('main',r['head'],P,self.cache); self.assertTrue(b['reused']); self.assertEqual(b['cost_units'],0)
    def test_stale(self):
        self.w.run_organum('main',self.g,P,self.cache)
        with self.assertRaises(ValueError): self.w.run_organum('main',self.g,P,self.cache)
    def test_logical_budget(self):
        w=o.OrganumWorld(self.root/'small.db'); g=w.init(1)
        with self.assertRaises(ValueError): w.run_organum('main',g,P,self.cache)
        self.assertEqual(self.cache.count(),0)
    def test_tamper(self):
        r=self.w.run_organum('main',self.g,P,self.cache); k=self.w.inspect(r['report'])['nodes']['thermal']
        with self.w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',k))
        with self.assertRaises(ValueError): self.w.verify_organum()
    def test_demo(self):
        d=demo(self.root/'demo'); self.assertEqual(d['integrity']['organum_reports'],4); self.assertEqual(d['integrity']['distinct_thermal_replays'],1); self.assertEqual(d['cache_entries'],1); self.assertEqual(sum(v['receipt']['compute_receipt']['solver_calls'] for v in d['variants'].values()),1)
