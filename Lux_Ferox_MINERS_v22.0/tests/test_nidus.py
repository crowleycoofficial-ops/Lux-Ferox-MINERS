import unittest,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
from nidus_ferox.engine import World
from nidus_ferox import models
from nidus_ferox.demo import ROOT

RC={'model':'electronic.rc.v1','parameters':{'R':1000.,'C':1e-6,'V':1.,'duration':.005}}
PANEL={'model':'thermal.panel.v1','parameters':{'width':1.,'thickness':.1,'fraction':.5,'k1':.1,'k2':.25,'cells':8,'topology':'series'}}
class TestNidus(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name)/'w.db'; self.w=World(self.path); self.g=self.w.init(20)
    def import_report(self):
        p=ROOT/'examples/lot15'; r=next(p.glob('40*.json')); return self.w.import_morphology('main',self.g,r,p/'selected_mesh.json',p/'selected.obj'),r.stem
    def test_genesis(self):
        self.assertEqual(self.w.head()[0],self.g); self.assertEqual(World(self.path).init(20),self.g)
    def test_branch_isolation(self):
        self.w.fork('alt',self.g); r=self.w.run('alt',self.g,[RC]); self.assertNotEqual(r['head'],self.g); self.assertEqual(self.w.head()[0],self.g)
    def test_stale(self):
        self.w.run('main',self.g,[RC]); self.assertRaises(ValueError,self.w.run,'main',self.g,[PANEL])
    def test_idempotent(self):
        r=self.w.run('main',self.g,[RC,RC]); self.assertEqual(r['new_results'],1); self.assertEqual(self.w.run('main',r['head'],[RC])['new_results'],0); self.assertEqual(self.w.head()[1]['budget_spent'],2)
    def test_budget(self):
        p=Path(self.tmp.name)/'low.db'; w=World(p); g=w.init(1); self.assertRaises(ValueError,w.run,'main',g,[RC]); self.assertEqual(w.head()[0],g)
    def test_parallel(self):
        a=self.w.run('main',self.g,[RC,PANEL],2); self.assertEqual(a['new_results'],2); self.assertEqual(a['workers'],2); self.assertTrue(all(self.w.inspect(x)['status']=='MODEL_CHECK_PASSED' for x in self.w.head()[1]['results']))
    def test_invalid_model(self):
        self.assertRaises(ValueError,self.w.run,'main',self.g,[{'model':'exec','parameters':{}}]); self.assertEqual(self.w.head()[0],self.g)
    def test_invalid_parameter(self):
        j={'model':RC['model'],'parameters':{**RC['parameters'],'C':0}}; self.assertRaises(ValueError,self.w.run,'main',self.g,[j])
    def test_failure_retained(self):
        with patch('nidus_ferox.models.execute',side_effect=RuntimeError('synthetic failure')): self.w.run('main',self.g,[RC])
        s=self.w.head()[1]; self.assertEqual(len(s['terril']),1); self.assertEqual(self.w.inspect(s['results'][0])['status'],'EXECUTION_FAILED')
    def test_report_import(self):
        h,r=self.import_report(); s=self.w.head()[1]; self.assertIn(r,s['imports']); e=self.w.inspect(s['entities'][r]); self.assertEqual(e['candidate_count'],40); self.assertFalse(e['mesh_closed_edge_check']); self.assertEqual(len(s['terril']),31)
    def test_report_regrade(self):
        h,r=self.import_report(); j={'model':'morphology.regrade.v1','parameters':{'report':r,'target':.45}}; self.w.run('main',h,[j]); out=self.w.inspect(self.w.head()[1]['results'][0]); self.assertEqual(out['data']['observables']['evaluated'],40); self.assertEqual(len(out['data']['observables']['front_ids']),4)
    def test_corrupt_artifact(self):
        p=ROOT/'examples/lot15'; x=Path(self.tmp.name)/'bad.obj'; x.write_text('broken'); self.assertRaises(ValueError,self.w.import_morphology,'main',self.g,next(p.glob('40*.json')),p/'selected_mesh.json',x)
    def test_flow(self):
        self.w.transfer('main',self.g,'sample',{'stock':10,'terril':0},[{'source':'stock','destination':'terril','grams':4}]); self.assertEqual(self.w.head()[1]['material_balances']['sample'],{'stock':6,'terril':4})
    def test_flow_overdraw(self):
        self.assertRaises(ValueError,self.w.transfer,'main',self.g,'sample',{'stock':10,'terril':0},[{'source':'stock','destination':'terril','grams':11}]); self.assertEqual(self.w.head()[0],self.g)
    def test_tamper(self):
        with sqlite3.connect(self.path) as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',self.g))
        self.assertRaises(ValueError,self.w.verify)
    def test_persistent_reopen(self):
        r=self.w.run('main',self.g,[RC]); other=World(self.path); self.assertEqual(other.head()[0],r['head']); self.assertEqual(other.verify()['integrity'],'PASS')
    def test_thermal_reference(self):
        out=models.execute(PANEL['model'],PANEL['parameters']); self.assertAlmostEqual(out['observables']['conductance'],10/7,places=10)
    def test_rc_reference(self):
        out=models.execute(RC['model'],RC['parameters']); self.assertTrue(out['check_passed']); self.assertAlmostEqual(out['observables']['final'],.993262053,places=8)
    def test_limits(self):
        self.assertRaises(ValueError,self.w.run,'main',self.g,[RC],5); self.assertRaises(ValueError,self.w.fork,'../x',self.g)
