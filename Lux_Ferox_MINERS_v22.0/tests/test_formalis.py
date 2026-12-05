import unittest,tempfile,json
from fractions import Fraction
from pathlib import Path
from formalis.engine import (run,analyze,canonical,var,num,add,mul,power,div,Z,TIME,TEMP,V,OHM,FARAD,dadd,dscale,FormalisWorld)
from formalis.demo import demo
P={'suite':'fixed_civil_v1'}
class FormalisTests(unittest.TestCase):
    def test_metrics(self):self.assertEqual(run(P)['metrics'],{'specimens':9,'normalized':7,'rejected':2,'pairs':21,'equivalent_pairs':10})
    def test_thermal(self):self.assertEqual(analyze('thermal')['canonical'],[{'monomial':[['y',1]],'coefficient':'-1'}])
    def test_reorder(self):self.assertEqual(analyze('thermal')['signature'],analyze('thermal_reordered')['signature'])
    def test_rc(self):self.assertEqual(analyze('thermal')['signature'],analyze('rc')['signature'])
    def test_abstract(self):self.assertEqual(analyze('thermal')['signature'],analyze('abstract_decay')['signature'])
    def test_expanded(self):self.assertEqual(analyze('abstract_expanded')['signature'],analyze('abstract_decay')['signature'])
    def test_quadratic(self):self.assertEqual(analyze('quadratic')['canonical'],[{'monomial':[['y',2]],'coefficient':'-1'}])
    def test_forced(self):self.assertNotEqual(analyze('forced_thermal')['signature'],analyze('thermal')['signature'])
    def test_bad_units(self):self.assertIn('dimensions',analyze('invalid_units')['reason'])
    def test_unknown_nonzero(self):self.assertIn('nonzero',analyze('unknown_denominator')['reason'])
    def test_rc_dimensions(self):self.assertEqual(dadd(OHM,FARAD),TIME)
    def test_voltage_rate(self):self.assertEqual(analyze('rc')['raw_dimension'],list(dadd(V,dscale(TIME,-1))))
    def test_exact_rational(self):self.assertEqual(canonical(div(num(2),num(3)),{},set()),({():Fraction(2,3)},Z))
    def test_polynomial_expansion(self):
        x=var('x');d={'x':Z};a=power(add(x,num(1)),2);b=add(power(x,2),mul(num(2),x),num(1));self.assertEqual(canonical(a,d,set()),canonical(b,d,set()))
    def test_cancellation(self):
        x=var('x');self.assertEqual(canonical(add(x,mul(num(-1),x)),{'x':TEMP},set()),({},TEMP))
    def test_nonmonomial_denominator(self):
        with self.assertRaises(ValueError):canonical(power(add(var('x'),num(1)),-1),{'x':Z},{'x'})
    def test_zero_denominator(self):
        with self.assertRaises(ValueError):canonical(power(num(0),-1),{},set())
    def test_invalid_request(self):
        for p in ({},{'suite':'other'},{**P,'extra':1}):
            with self.assertRaises(ValueError):run(p)
    def test_reproducibility(self):self.assertEqual(run(P),json.loads(json.dumps(run(P))))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d);self.assertEqual(r['integrity']['formalis_reports'],1);self.assertTrue(r['repeat_receipt']['reused']);self.assertEqual(r['receipt']['head'],r['repeat_receipt']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=FormalisWorld(Path(d)/'w.db');g=w.init(10);w.run_formalis('main',g,P)
            with self.assertRaises(ValueError):w.run_formalis('main',g,P)
    def test_physical_status(self):self.assertFalse(run(P)['physical_validation'])
    def test_request(self):self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/'examples/lot36/request.json').read_text()),P)
