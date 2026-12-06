import unittest
from operations.lab_metrology import audit,quantity

def fixture():
    s=dict(id="s",url="https://example.org/lab",title="Synthetic laboratory record",publication_date=None,kind="primary-document",visibility="public",origin_group=None,origin_status="unknown")
    c=dict(source_id="s",locator="p. 1")
    m=dict(id="m",quantity="mass",value=10,unit="g",resolution=0.01,uncertainty=dict(kind="standard",value=2,unit="mg",coverage_factor=None,citation=c.copy()),measurement_date="2025-03-01",calibration=dict(date="2025-01-01",valid_until="2025-12-31",citation=c.copy()),citation=c.copy(),limitations=["Synthetic fixture"],reported_flags=[])
    return dict(schema="lf.skywatch.lab-metrology.v1",sources=[s],measurements=[m])
def row(f):return audit(f)["measurements"][0]
class MetrologyTests(unittest.TestCase):
    def test_mass(self):
        r=row(fixture());self.assertAlmostEqual(r["normalized_value"],0.01);self.assertAlmostEqual(r["normalized_uncertainty"],0.000002)
    def test_temperature_offset(self):
        self.assertAlmostEqual(quantity(0,"degC"),273.15)
        self.assertAlmostEqual(quantity(2,"degC",True),2)
    def test_volume(self):self.assertAlmostEqual(quantity(500,"mL"),0.5)
    def test_dimension(self):
        f=fixture();f["measurements"][0]["unit"]="K"
        with self.assertRaises(ValueError):audit(f)
    def test_uncertainty_dimension(self):
        f=fixture();f["measurements"][0]["uncertainty"]["unit"]="K"
        with self.assertRaises(ValueError):audit(f)
    def test_nonfinite(self):
        for v in (float("nan"),float("inf"),True):
            f=fixture();f["measurements"][0]["value"]=v
            with self.assertRaises(ValueError):audit(f)
    def test_negative_mass(self):
        f=fixture();f["measurements"][0]["value"]=-1
        with self.assertRaises(ValueError):audit(f)
    def test_unknowns(self):
        f=fixture();m=f["measurements"][0];m["uncertainty"]=m["resolution"]=m["calibration"]=None
        self.assertEqual(row(f)["review_flags"],["calibration-not-documented","resolution-unknown","uncertainty-unknown"])
    def test_expanded(self):
        f=fixture();u=f["measurements"][0]["uncertainty"];u.update(kind="expanded",coverage_factor=2)
        self.assertEqual(row(f)["coverage_factor"],2)
        u["coverage_factor"]=None
        with self.assertRaises(ValueError):audit(f)
    def test_standard_factor(self):
        f=fixture();f["measurements"][0]["uncertainty"]["coverage_factor"]=2
        with self.assertRaises(ValueError):audit(f)
    def test_zero_uncertainty(self):
        f=fixture();f["measurements"][0]["uncertainty"]["value"]=0
        self.assertIn("zero-uncertainty-review",row(f)["review_flags"])
    def test_calibration_window(self):
        f=fixture();f["measurements"][0]["measurement_date"]="2026-01-01"
        self.assertEqual(row(f)["calibration_status"],"outside-declared-window")
    def test_calibration_unknown(self):
        f=fixture();f["measurements"][0]["measurement_date"]=None
        self.assertEqual(row(f)["calibration_status"],"incomplete")
    def test_reversed_calibration(self):
        f=fixture();f["measurements"][0]["calibration"]["valid_until"]="2024-01-01"
        with self.assertRaises(ValueError):audit(f)
    def test_reported_artifact(self):
        f=fixture();f["measurements"][0]["reported_flags"]=["artifact-suspected"]
        self.assertEqual(row(f)["status"],"review-required")
    def test_missing_citation(self):
        f=fixture();f["measurements"][0]["citation"]["locator"]=""
        with self.assertRaises(ValueError):audit(f)
    def test_private(self):
        f=fixture();f["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_no_operational_units(self):
        f=fixture();f["measurements"][0]["unit"]="m/s"
        with self.assertRaises(ValueError):audit(f)
    def test_no_automatic_acceptance(self):
        self.assertEqual(row(fixture())["status"],"no-structural-discrepancy-detected")
        self.assertIn("no calibration authentication",audit(fixture())["scope"])
if __name__=="__main__":unittest.main()
