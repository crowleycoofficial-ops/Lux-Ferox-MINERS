import unittest
from operations.falsificatio import audit

def fixture():
    s=dict(id="s",url="https://example.org/study",title="Synthetic study",publication_date=None,kind="primary-document",visibility="public",origin_group=None,origin_status="unknown")
    c=dict(source_id="s",locator="p. 1")
    h=[dict(id=k,statement="Synthetic hypothesis "+k,scope="Bench laboratory benchmark",assumptions=["Declared conditions"],limitations=["Synthetic fixture"],citation=c.copy()) for k in ("h1","h2")]
    t=dict(id="t",kind="laboratory-benchmark",question="Is the declared observation present?",criteria_date="2025-01-01",citation=c.copy(),predictions=[dict(hypothesis_id="h1",expected=["present"],refuting=["absent"]),dict(hypothesis_id="h2",expected=["absent"],refuting=["present"])],limitations=["Synthetic fixture"])
    r=dict(test_id="t",outcome="present",observation_date="2025-02-01",criteria_followed="yes",assumptions_status="met-as-reported",quality_status="adequate-as-reported",citation=c.copy(),limitations=["Synthetic fixture"])
    return dict(schema="lf.skywatch.falsificatio.v1",sources=[s],hypotheses=h,tests=[t],results=[r])
def row(f):return audit(f)["tests"][0]
class FalsificatioTests(unittest.TestCase):
    def test_competing_predictions(self):
        r=row(fixture());self.assertTrue(r["discriminating_as_declared"])
        self.assertEqual([x["state"] for x in r["assessments"]],["consistent-with-declared-prediction","inconsistent-with-declared-prediction"])
    def test_absence(self):
        f=fixture();f["results"][0]["outcome"]="absent"
        self.assertEqual(row(f)["assessments"][0]["state"],"inconsistent-with-declared-prediction")
    def test_inconclusive(self):
        f=fixture();f["results"][0]["outcome"]="inconclusive"
        self.assertIn("inconclusive-result",row(f)["review_flags"])
        self.assertTrue(all(x["state"]=="not-evaluable" for x in row(f)["assessments"]))
    def test_identical_predictions(self):
        f=fixture();p=f["tests"][0]["predictions"];p[1].update(expected=["present"],refuting=["absent"])
        self.assertFalse(row(f)["discriminating_as_declared"])
        self.assertIn("identical-predictions",row(f)["review_flags"])
    def test_no_result(self):
        f=fixture();f["results"]=[]
        self.assertIn("result-missing",row(f)["review_flags"])
    def test_posthoc(self):
        f=fixture();f["tests"][0]["criteria_date"]="2025-03-01"
        self.assertIn("criteria-not-established-before-observation",row(f)["review_flags"])
    def test_same_day(self):
        f=fixture();f["tests"][0]["criteria_date"]=f["results"][0]["observation_date"]
        self.assertIn("criteria-not-established-before-observation",row(f)["review_flags"])
    def test_missing_date(self):
        f=fixture();f["tests"][0]["criteria_date"]=None
        self.assertIn("temporal-order-unknown",row(f)["review_flags"])
    def test_deviation(self):
        f=fixture();f["results"][0]["criteria_followed"]="no"
        self.assertIn("criteria-adherence-unresolved",row(f)["review_flags"])
    def test_assumptions(self):
        f=fixture();f["results"][0]["assumptions_status"]="unknown"
        self.assertIn("assumptions-unresolved",row(f)["review_flags"])
    def test_quality(self):
        f=fixture();f["results"][0]["quality_status"]="inadequate"
        self.assertIn("quality-unresolved",row(f)["review_flags"])
    def test_overlap(self):
        f=fixture();f["tests"][0]["predictions"][0]["refuting"]=["present"]
        with self.assertRaises(ValueError):audit(f)
    def test_single_hypothesis(self):
        f=fixture();f["tests"][0]["predictions"].pop()
        with self.assertRaises(ValueError):audit(f)
    def test_missing_hypothesis(self):
        f=fixture();f["tests"][0]["predictions"][0]["hypothesis_id"]="unknown"
        with self.assertRaises(ValueError):audit(f)
    def test_duplicate_result(self):
        f=fixture();f["results"].append(f["results"][0])
        with self.assertRaises(ValueError):audit(f)
    def test_missing_limitations(self):
        f=fixture();f["results"][0]["limitations"]=[]
        with self.assertRaises(ValueError):audit(f)
    def test_missing_citation(self):
        f=fixture();f["tests"][0]["citation"]["locator"]=""
        with self.assertRaises(ValueError):audit(f)
    def test_private(self):
        f=fixture();f["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_untested_hypothesis(self):
        f=fixture();f["hypotheses"].append(dict(f["hypotheses"][0],id="h3"))
        self.assertEqual(audit(f)["hypotheses"][-1]["test_states"],{})
    def test_no_promotion(self):
        self.assertIn("no authenticated preregistration",audit(fixture())["scope"])
if __name__=="__main__":unittest.main()
