import json,tempfile,unittest
from fractions import Fraction as F
from pathlib import Path
from synthesis.engine import (run,simulate,modes,compatible,interfaces,P,PORT,C,CASES,
                              PROFILES,STEPS,SynthesisWorld)
from synthesis.demo import demo
from formalis.engine import analyze
from nidus_ferox.engine import sha

class SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run(P);cls.rows={(r['case'],r['profile']):r for r in cls.r['experiments']}
    def test_fixed_suite(self):
        for p in (None,{}, {'suite':'other'}, {**P,'extra':True}):
            with self.assertRaises(ValueError):run(p)
    def test_invalid_case(self):
        with self.assertRaises(ValueError):simulate('other','gradient')
    def test_invalid_profile(self):
        with self.assertRaises(ValueError):simulate('coupled','other')
    def test_ports(self):self.assertEqual([x['compatible'] for x in interfaces()],[True,False,False,False,False])
    def test_port_types(self):
        self.assertFalse(compatible({**PORT,'direction':'out','step_s':True},{**PORT,'direction':'in'}))
        self.assertFalse(compatible(None,{}))
    def test_experiments(self):self.assertEqual(len(self.rows),8);self.assertEqual(self.r['metrics']['transitions'],192)
    def test_energy(self):
        for r in self.rows.values():
            for row in r['history']:
                self.assertEqual(F(row['energy_J'])+F(row['ambient_cumulative_J']),40)
                self.assertEqual(sum(c*F(y) for c,y in zip(C,row['excess_K'])),F(row['energy_J']))
    def test_local_balance(self):
        for r in self.rows.values():
            for a,b in zip(r['history'],r['history'][1:]):
                q=F(a['exchange_A_to_B_J']);l=tuple(map(F,a['ambient_step_J']))
                self.assertEqual([c*(F(z)-F(y)) for c,y,z in zip(C,a['excess_K'],b['excess_K'])],[-q-l[0],q-l[1]])
    def test_ambient_ledger(self):
        for r in self.rows.values():
            for a,b in zip(r['history'],r['history'][1:]):
                self.assertEqual(F(b['ambient_cumulative_J'])-F(a['ambient_cumulative_J']),sum(map(F,a['ambient_step_J'])))
    def test_isolated(self):
        self.assertEqual(self.rows['isolated','gradient']['metrics']['final_excess_K'],[20,0])
    def test_coupled(self):
        m=self.rows['coupled','gradient']['metrics'];self.assertEqual(m['final_energy_J'],40);self.assertLess(m['final_gap_K'],0.08)
    def test_no_ambient_internal_loss(self):
        for p in PROFILES:
            self.assertEqual(self.rows['coupled',p]['metrics']['ambient_energy_J'],0)
    def test_uniform(self):
        for k in CASES:
            for row in self.rows[k,'uniform']['history']:
                self.assertEqual(F(row['excess_K'][0]),F(row['excess_K'][1]))
    def test_mean_mode(self):
        for p in PROFILES:
            a=self.rows['ambient',p]['history'];b=self.rows['composite',p]['history']
            self.assertEqual([r['energy_J'] for r in a],[r['energy_J'] for r in b])
    def test_gap_mode(self):
        self.assertEqual(modes(PROFILES['gradient'],F(1,4),F(1,8),1),(F(15),F(5,3)))
    def test_exact_mode(self):
        for (k,p),r in self.rows.items():
            for a in r['history']:
                self.assertEqual(tuple(map(F,a['excess_K'])),modes(PROFILES[p],*CASES[k],a['step']))
    def test_maximum(self):
        for r in self.rows.values():
            self.assertTrue(all(0<=F(v)<=20 for row in r['history'] for v in row['excess_K']))
    def test_continuous_discrepancy(self):
        self.assertGreater(self.rows['composite','gradient']['metrics']['max_discretization_error_K'],0)
        self.assertEqual(self.rows['isolated','gradient']['metrics']['max_discretization_error_K'],0)
    def test_provenance(self):self.assertEqual(self.r['formal_thermal_sha256'],sha(analyze('thermal')))
    def test_residues(self):self.assertEqual(sum(x['kind']=='INTERFACE_MISMATCH' for x in self.r['residues']),4)
    def test_reproducibility(self):self.assertEqual(run(P),json.loads(json.dumps(self.r)))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d);self.assertEqual(r['integrity']['synthesis_reports'],1);self.assertTrue(r['repeat_receipt']['reused']);self.assertEqual(r['receipt']['head'],r['repeat_receipt']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=SynthesisWorld(Path(d)/'w.db');g=w.init(10);w.run_synthesis('main',g,P)
            with self.assertRaises(ValueError):w.run_synthesis('main',g,P)
    def test_request(self):self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/'examples/lot38/request.json').read_text()),P)
