import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from physical_framework import models as m
from physical_framework.demo import PANEL,jobs,demo
from physical_framework.engine import PhysicalWorld

class ModelTests(unittest.TestCase):
    def test_scale_series(self): self.assertAlmostEqual(m.effective(PANEL),1/7)
    def test_scale_parallel(self): self.assertAlmostEqual(m.effective({**PANEL,'topology':'parallel'}),.175)
    def test_coupled_balance(self):
        r=m.buffer(PANEL); o=r['observables']; self.assertTrue(r['check_passed']); self.assertLess(o['energy_residual'],1e-7); self.assertLessEqual(abs(o['water_residual']),1e-12)
        self.assertGreater(o['vapor_final'],PANEL['vapor_initial']); self.assertLess(o['T_final'],PANEL['T_initial'])
    def test_closed_analytic(self):
        o=m.buffer({**PANEL,'closed':True})['observables']; self.assertEqual(o['G'],0); self.assertLess(o['closed_reference_error_kg'],1e-8); self.assertLess(o['energy_residual'],1e-7)
    def test_stationary_equilibrium(self):
        r=m.buffer({**PANEL,'T_initial':25.,'T_ambient':25.,'vapor_initial':.02}); self.assertAlmostEqual(r['observables']['T_final'],25); self.assertAlmostEqual(r['observables']['vapor_final'],.02)
    def test_convergence(self):
        o=m.buffer(PANEL)['observables']; self.assertLess(o['temperature_convergence_K'],1e-4); self.assertLess(o['moisture_convergence_kg'],1e-7)
    def test_invalid_inputs(self):
        for p in ({**PANEL,'total_water':0},{**PANEL,'closed':1},{**PANEL,'vapor_initial':.05},{**PANEL,'tau':60,'duration':86400},{**PANEL,'k1':float('nan')},{**PANEL,'extra':0}):
            with self.subTest(p=p), self.assertRaises(ValueError): m.buffer(p)
    def test_fit_and_holdout(self):
        r=m.calibration(jobs()[2]['parameters']); self.assertTrue(r['check_passed']); self.assertAlmostEqual(r['observables']['G_fit'],7.,places=5); self.assertLess(r['observables']['holdout_rmse'],1e-6)
    def test_bad_holdout_does_not_change_fit(self):
        a=m.calibration(jobs()[2]['parameters']); b=m.calibration(jobs()[3]['parameters']); self.assertEqual(a['observables']['G_fit'],b['observables']['G_fit']); self.assertFalse(b['check_passed']); self.assertGreater(b['observables']['holdout_rmse'],.9)
    def test_calibration_bad_times(self):
        p=jobs()[2]['parameters']; p['times'][1]=0
        with self.assertRaises(ValueError): m.calibration(p)
    def test_unknown_model(self):
        with self.assertRaises(ValueError): m.execute('other',{})

class WorldTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.w=PhysicalWorld(Path(self.t.name)/'w.db'); self.g=self.w.init(100)
    def test_persistence_replay(self):
        j=jobs()[2]; a=self.w.run_physical('main',self.g,[j,j]); self.assertEqual(a['new_results'],1); self.assertEqual(a['cost_units'],3)
        w=PhysicalWorld(self.w.path); b=w.run_physical('main',a['head'],[j]); self.assertEqual(b['new_results'],0); self.assertEqual(w.verify()['integrity'],'PASS')
    def test_negative_terril(self):
        self.w.run_physical('main',self.g,[jobs()[3]]); s=self.w.head()[1]; self.assertEqual(len(s['terril']),1); self.assertEqual(self.w.inspect(s['results'][0])['status'],'MODEL_DISCREPANCY')
    def test_execution_failure_terril(self):
        with patch('physical_framework.models.execute',side_effect=RuntimeError('test')): self.w.run_physical('main',self.g,[jobs()[2]])
        s=self.w.head()[1]; self.assertEqual(len(s['terril']),1); self.assertEqual(self.w.inspect(s['results'][0])['status'],'EXECUTION_FAILED')
    def test_branches_and_stale(self):
        self.w.fork('other',self.g); self.w.run_physical('main',self.g,[jobs()[2]]); self.assertEqual(self.w.head('other')[0],self.g)
        with self.assertRaises(ValueError): self.w.run_physical('main',self.g,[jobs()[3]])
    def test_budget(self):
        w=PhysicalWorld(Path(self.t.name)/'small.db'); g=w.init(1)
        with self.assertRaises(ValueError): w.run_physical('main',g,[jobs()[2]])
        self.assertEqual(w.head()[0],g)
    def test_old_models_interoperate(self):
        old={'model':'electronic.rc.v1','parameters':{'R':1000.,'C':1e-6,'V':1.,'duration':.005}}
        a=self.w.run('main',self.g,[old]); self.w.run_physical('main',a['head'],[jobs()[2]]); self.assertEqual(len(self.w.head()[1]['results']),2); self.assertEqual(self.w.verify()['integrity'],'PASS')
    def test_demo(self):
        b=demo(Path(self.t.name)/'demo.db'); self.assertEqual(b['metrics'],{'experiments':4,'model_checks_passed':3,'discrepancies':1,'residues':1,'physical_validations':0}); self.assertEqual(b['replay']['new_results'],0)
