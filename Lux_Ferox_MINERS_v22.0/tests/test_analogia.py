import json,tempfile,unittest
from fractions import Fraction
from pathlib import Path
from analogia.engine import run, prediction, P, AnalogiaWorld, TOL
from analogia.demo import demo
from formalis.engine import run as formal_run
from nidus_ferox.engine import sha

class AnalogiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run(P);cls.rows=cls.r['comparisons']
    def test_pairs(self):self.assertEqual(len(self.rows),15)
    def test_eligible(self):self.assertEqual(sum(r['status']=='EXACT_NORMALIZED_RHS_EQUAL' for r in self.rows),9)
    def test_ineligible(self):self.assertEqual(sum(r['status']=='DIFFERENT_NORMALIZED_RHS' for r in self.rows),6)
    def test_no_execution_for_mismatch(self):
        for r in self.rows:
            if r['status']=='DIFFERENT_NORMALIZED_RHS':self.assertNotIn('observations',r)
    def test_local(self):self.assertEqual(self.r['metrics']['fragmented']['eligible_pairs'],3)
    def test_qualified(self):self.assertEqual(self.r['metrics']['fragmented']['qualified_pairs'],1);self.assertEqual(self.r['metrics']['shared']['qualified_pairs'],3)
    def test_coverage(self):self.assertEqual(self.r['metrics']['fragmented']['targets_with_tolerance'],1);self.assertEqual(self.r['metrics']['shared']['targets_with_tolerance'],3)
    def test_cross_domain(self):self.assertEqual(self.r['metrics']['shared']['cross_domain_qualified'],2)
    def test_no_false_analogy(self):
        for r in self.rows:
            if r['target'] in ('quadratic','forced_thermal'):self.assertEqual(r['status'],'DIFFERENT_NORMALIZED_RHS')
    def test_signature(self):
        for r in self.rows:self.assertEqual(r['source_signature']==r['target_signature'],r['status']=='EXACT_NORMALIZED_RHS_EQUAL')
    def test_provenance(self):self.assertEqual(self.r['formalis_sha256'],sha(formal_run({'suite':'fixed_civil_v1'})))
    def test_analytic_accuracy(self):self.assertLess(prediction('closed_form',1,Fraction(2),12)['error_ratio'],1e-15)
    def test_euler_not_qualified(self):self.assertGreater(prediction('euler',32,Fraction(2),1)['error_ratio'],TOL)
    def test_rk4_not_qualified(self):self.assertGreater(prediction('rk4',8,Fraction(2),1)['error_ratio'],TOL)
    def test_scale_invariance(self):
        a=prediction('closed_form',1,Fraction(1),20);b=prediction('closed_form',1,Fraction(1),12)
        self.assertEqual(a['ratio'],b['ratio']);self.assertAlmostEqual(a['physical_value']/20,b['physical_value']/12)
    def test_time_mapping(self):
        r=next(r for r in self.rows if r['origin']=='thermal' and r['target']=='rc');self.assertEqual([x['time_s'] for x in r['observations']],['5','10','20']);self.assertEqual({x['unit'] for x in r['observations']},{'V'})
    def test_residues(self):self.assertEqual(sum(r['kind']=='DIFFERENT_RHS' for r in self.r['residues']),6);self.assertEqual(sum(r['kind']=='TOLERANCE_NOT_MET' for r in self.r['residues']),6)
    def test_invalid(self):
        for p in (None,{}, {'suite':'other'}, {**P,'extra':True}):
            with self.assertRaises(ValueError):run(p)
    def test_reproducibility(self):self.assertEqual(run(P),json.loads(json.dumps(self.r)))
    def test_status(self):self.assertFalse(self.r['physical_validation'])
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d);self.assertEqual(r['integrity']['analogia_reports'],1);self.assertTrue(r['repeat_receipt']['reused']);self.assertEqual(r['receipt']['head'],r['repeat_receipt']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=AnalogiaWorld(Path(d)/'w.db');g=w.init(10);w.run_analogia('main',g,P)
            with self.assertRaises(ValueError):w.run_analogia('main',g,P)
    def test_request(self):self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/'examples/lot37/request.json').read_text()),P)
