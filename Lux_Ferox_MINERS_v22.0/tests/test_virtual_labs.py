import tempfile, unittest, sqlite3
from pathlib import Path
import numpy as np
import registry
from blast_furnace import engine as f
from virtual_labs import solvers as v, engine as e, demo
class VirtualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name); cls.args=demo.prepare(cls.root); cls.a=e.run(*cls.args,cls.root/'labs',cls.root/'ledger.db'); cls.report=f.read(cls.a['snapshot'])
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_uniform(self):
        r=v.conduction(np.ones((4,5))*2,[.2]*5,[.25]*4); self.assertAlmostEqual(r['conductance_W_m2K'],2); self.assertLess(r['balance_W_per_m'],1e-10)
    def test_series(self): self.assertAlmostEqual(v.panel(1,.1,.75,'series',.1,.25,8)['conductance_W_m2K'],1/(.075/.1+.025/.25))
    def test_parallel(self): self.assertAlmostEqual(v.panel(1,.1,.75,'parallel',.1,.25,8)['conductance_W_m2K'],(.75*.1+.25*.25)/.1)
    def test_reversed(self): self.assertAlmostEqual(v.conduction([[2]], [1], [1],0,3)['conductance_W_m2K'],2)
    def test_heterogeneous(self):
        r=v.conduction([[1.,2.],[3.,1.]],[.5,.5],[.5,.5]); self.assertLess(r['balance_W_per_m'],1e-10); self.assertGreater(r['temperature_min_K_relative'],0); self.assertLess(r['temperature_max_K_relative'],1); self.assertGreater(r['conductance_W_m2K'],1); self.assertLess(r['conductance_W_m2K'],3)
    def test_invalid(self):
        for k in [[[0]],[[float('nan')]],[[1,2]]]:
            with self.assertRaises(ValueError): v.conduction(k,[1],[1])
        with self.assertRaises(ValueError): v.panel(1,1,.5,'wrong',1,1,8)
    def test_truss(self):
        r=v.truss(); self.assertLess(r['error_m'],1e-12); self.assertLess(r['force_balance_N'],1e-9)
    def test_rc(self): self.assertLess(v.rc()['maximum_error_V'],1e-8)
    def test_robot(self): self.assertLess(v.robot()['jacobian_max_error_m_per_rad'],1e-7)
    def test_gyroid(self):
        r=v.gyroid(16); self.assertTrue(r['faces']); self.assertTrue(all(0<=i<len(r['vertices']) for face in r['faces'] for i in face)); self.assertTrue(all(0<=x<=1.000001 for p in r['vertices'] for x in p))
        with self.assertRaises(ValueError): v.gyroid(100)
    def test_manager(self):
        self.assertEqual(self.report['metrics']['experiments'],7); self.assertEqual(self.report['metrics']['model_checks_passed'],7); self.assertEqual(self.report['metrics']['physical_validations'],0); self.assertTrue(all(not r['physical_validation'] for r in self.report['results']))
    def test_replay(self):
        b=e.run(*self.args,self.root/'labs',self.root/'ledger.db'); self.assertEqual(b['sha256'],self.a['sha256']); self.assertEqual(b['receipts_inserted'],0); self.assertEqual(self.a['receipts_inserted'],20)
    def test_scene_mesh(self):
        for h in [self.a['scene_sha256'],self.a['mesh_sha256']]:
            p=self.root/'labs'/(h+'.json'); self.assertEqual(registry.digest(p.read_bytes()),h)
        scene=f.read(self.root/'labs'/(self.a['scene_sha256']+'.json')); self.assertEqual(len(scene['panels']),3); self.assertEqual(scene['gyroid_mesh_sha256'],self.a['mesh_sha256'])
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/Path(self.args[-1]).name; p.write_text('{}')
            with self.assertRaises(ValueError): e.run(*self.args[:-1],p,Path(t)/'output',Path(t)/'ledger')
    def test_ledger_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t); e.run(*self.args,t/'out',t/'ledger');
            with sqlite3.connect(t/'ledger') as c: c.execute("UPDATE virtual_ledger SET payload=x'00' WHERE rowid=(SELECT min(rowid) FROM virtual_ledger)")
            with self.assertRaises(ValueError): e.run(*self.args,t/'out',t/'ledger')
    def test_residues(self):
        self.assertEqual(len(self.report['terril']),13); self.assertEqual(sum(r['kind']=='inherited_workshop_residue' for r in self.report['terril']),9); self.assertEqual(self.report['catalog']['EVOLUTION LAB'],'NOT_IMPLEMENTED')
