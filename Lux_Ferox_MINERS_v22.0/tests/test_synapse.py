import copy,tempfile,unittest
from pathlib import Path
from synapse.engine import ResearchWorld,plan,discover,assess,check_plan
from synapse.demo import FIXED,demo
from nidus_ferox.engine import sha

class SynapseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.w=ResearchWorld(Path(self.tmp.name)/'w.db'); self.g=self.w.init(100); self.p=plan('laminate_orientation',FIXED)
    def test_catalog(self): self.assertEqual(len(discover()['models']),5)
    def test_fixed_factor(self):
        with self.assertRaises(ValueError): plan('laminate_orientation',{**FIXED,'topology':'series'})
    def test_unknown(self):
        with self.assertRaises(ValueError): plan('unknown',FIXED)
    def test_nonfinite(self):
        with self.assertRaises(ValueError): plan('laminate_orientation',FIXED,min_effect=float('nan'))
    def test_tampered(self):
        q=copy.deepcopy(self.p); q['jobs'][1]['parameters']['k1']=.2
        with self.assertRaises(ValueError): check_plan(q)
    def test_supported(self):
        r=self.w.research('main',self.g,self.p); self.assertEqual(r['assessment']['verdict'],'SUPPORTED_IN_MODEL'); self.assertEqual(r['new_results'],2)
        self.assertAlmostEqual(r['assessment']['delta'], -9/28, places=10); self.assertFalse(r['assessment']['physical_validation'])
    def test_replay(self):
        r=self.w.research('main',self.g,self.p); q=self.w.research('main',r['head'],self.p); self.assertEqual(q['head'],r['head']); self.assertEqual(q['cost_units'],0); self.assertTrue(q['reused_assessment'])
    def test_contradiction_reuses(self):
        r=self.w.research('main',self.g,self.p); q=self.w.research('main',r['head'],plan('laminate_orientation',FIXED,'increase')); self.assertEqual(q['new_results'],0); self.assertEqual(q['assessment']['verdict'],'CONTRADICTED_IN_MODEL'); self.assertEqual(len(self.w.head()[1]['terril']),1)
    def test_effect_inconclusive(self):
        q=self.w.research('main',self.g,plan('laminate_orientation',FIXED,min_effect=.5)); self.assertEqual(q['assessment']['verdict'],'INCONCLUSIVE_EFFECT')
    def test_control_inconclusive(self):
        r=self.w.research('main',self.g,self.p); obs=[self.w.inspect(x) for x in r['assessment']['result_ids']]; obs[0]['status']='MODEL_DISCREPANCY'; self.assertEqual(assess(self.p,obs)['verdict'],'INCONCLUSIVE_NUMERICAL_CONTROL')
    def test_mismatch(self):
        r=self.w.research('main',self.g,self.p); obs=[self.w.inspect(x) for x in r['assessment']['result_ids']]
        with self.assertRaises(ValueError): assess(self.p,obs[::-1])
    def test_registered_before_result(self):
        r=self.w.research('main',self.g,self.p); final=self.w.head()[1]; result_state=self.w.inspect(final['parent']); registered=self.w.inspect(result_state['parent']); self.assertIn('synapse-plan:'+sha(self.p),registered['entities']); self.assertFalse(registered['results'])
    def test_stale(self):
        self.w.research('main',self.g,self.p)
        with self.assertRaises(ValueError): self.w.research('main',self.g,self.p)
    def test_branch(self):
        self.w.fork('other',self.g); self.w.research('main',self.g,self.p); self.assertEqual(self.w.knowledge('other')['assessments'],[])
    def test_budget(self):
        w=ResearchWorld(Path(self.tmp.name)/'small.db'); g=w.init(1)
        with self.assertRaises(ValueError): w.research('main',g,self.p)
        self.assertFalse(w.head()[1]['results']); self.assertEqual(w.head()[1]['budget_spent'],0)
    def test_verify(self):
        self.w.research('main',self.g,self.p); self.assertEqual(self.w.verify_research()['integrity'],'PASS'); self.assertEqual(len(self.w.knowledge()['assessments']),1)
    def test_demo(self):
        d=demo(Path(self.tmp.name)/'demo.db'); self.assertEqual(d['metrics']['new_solver_results'],4); self.assertEqual(d['metrics']['residues'],2); self.assertEqual(d['metrics']['verdicts']['SUPPORTED_IN_MODEL'],2)
    def test_thickness(self):
        r=self.w.research('main',self.g,plan('panel_thickness',{**{k:v for k,v in FIXED.items() if k!='thickness'},'topology':'series'})); self.assertEqual(r['assessment']['verdict'],'SUPPORTED_IN_MODEL')
