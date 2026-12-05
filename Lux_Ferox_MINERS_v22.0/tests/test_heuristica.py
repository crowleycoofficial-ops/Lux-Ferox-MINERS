import json, tempfile, unittest
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from heuristica.engine import run, validate, solve, reference, METHODS, HYPOTHESES, TIMES, HeuristicaWorld
from heuristica.demo import demo, timings
from inventio.engine import predictions
from nidus_ferox.engine import sha
P={'method':'rk4','resolution':32}

class HeuristicaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r={(m,n):run({'method':m,'resolution':n}) for m,ns in METHODS.items() for n in ns}
    def test_invalid(self):
        for p in ({},{**P,'extra':0},{**P,'resolution':True},{**P,'resolution':0},{**P,'method':'other'},{**P,'resolution':2048}):
            with self.assertRaises((ValueError,TypeError)): validate(p)
    def test_cases(self): self.assertEqual(len(self.r),13)
    def test_observations(self):
        for r in self.r.values(): self.assertEqual(len(r['observations']),6)
    def test_reference(self): self.assertAlmostEqual(float(reference(120000,80,1800)),6.023884238244043)
    def test_closed(self): self.assertLess(self.r['closed_form',1]['metrics']['max_error_K'],1e-13)
    def test_euler_convergence(self):
        e=[self.r['euler',n]['metrics']['max_error_K'] for n in METHODS['euler']]; self.assertTrue(all(a>b for a,b in zip(e,e[1:])))
    def test_rk4_convergence(self):
        e=[self.r['rk4',n]['metrics']['max_error_K'] for n in METHODS['rk4']]; self.assertTrue(all(a>b for a,b in zip(e,e[1:])))
    def test_taylor_convergence(self):
        e=[self.r['taylor',n]['metrics']['max_error_K'] for n in METHODS['taylor']]; self.assertTrue(all(a>b for a,b in zip(e,e[1:])))
    def test_taylor_bound(self):
        for n in METHODS['taylor']:
            for row in self.r['taylor',n]['observations']:
                c,g=HYPOTHESES[row['hypothesis']]; x=Fraction(g*row['time_s'],c); term=Fraction(1); poly=term
                for k in range(1,n+1): term*= -x/k; poly+=term
                with localcontext() as ctx:
                    ctx.prec=70; exact=Decimal(20*poly.numerator)/Decimal(poly.denominator); b=Fraction(row['taylor_truncation_bound_K']); bound=Decimal(b.numerator)/Decimal(b.denominator)
                    self.assertLessEqual(abs(exact-reference(c,g,row['time_s'])),bound)
    def test_balance(self):
        for r in self.r.values(): self.assertLess(r['metrics']['max_abs_balance_J'],1e-8)
    def test_work(self):
        for (m,n),r in self.r.items():
            self.assertEqual(r['metrics']['work'],{'rhs_calls':6*n*(1 if m=='euler' else 4 if m=='rk4' else 0),'exp_calls':6 if m=='closed_form' else 0,'series_terms':6*(n+1) if m=='taylor' else 0})
    def test_equivalent_hypotheses(self):
        for r in self.r.values():
            obs=r['observations']; self.assertEqual([x['excess_K'] for x in obs if x['hypothesis']=='A'],[x['excess_K'] for x in obs if x['hypothesis']=='B'])
    def test_tolerances(self):
        self.assertTrue(self.r['rk4',32]['metrics']['tolerances_met']['1e-06']); self.assertFalse(self.r['euler',512]['metrics']['tolerances_met']['0.001'])
    def test_provenance(self):
        for r in self.r.values(): self.assertEqual(r['inventio_predictions_sha256'],sha(predictions()))
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_no_physical_validation(self): self.assertTrue(all(not r['physical_validation'] for r in self.r.values()))
    def test_timings(self):
        t=timings(2); self.assertEqual(len(t),13); self.assertTrue(all(v['median_cpu_ns_per_six_solves']>0 for v in t.values()))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            w=HeuristicaWorld(Path(d)/'w.db'); g=w.init(10); a=w.run_heuristica('main',g,P); b=w.run_heuristica('main',a['head'],P); self.assertTrue(b['reused']); self.assertEqual(a['report'],b['report']); self.assertEqual(w.verify_heuristica()['heuristica_reports'],1)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=HeuristicaWorld(Path(d)/'w.db'); g=w.init(10); w.run_heuristica('main',g,P)
            with self.assertRaises(ValueError): w.run_heuristica('main',g,P)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=HeuristicaWorld(Path(d)/'w.db'); g=w.init(1); a=w.run_heuristica('main',g,P)
            with self.assertRaises(ValueError): w.run_heuristica('main',a['head'],{'method':'euler','resolution':8})
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d); self.assertEqual(len(r['variants']),13); self.assertEqual(r['integrity']['heuristica_reports'],13)
    def test_request(self): self.assertEqual(validate(json.loads((Path(__file__).resolve().parents[1]/'examples/lot35/request.json').read_text())),P)
