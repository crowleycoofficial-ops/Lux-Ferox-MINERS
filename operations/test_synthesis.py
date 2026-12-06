import copy
import unittest
from operations.synthesis import audit,load,digest
from operations.test_hermeneutica import fixture as herm
from operations.test_lab_metrology import fixture as lab
from operations.test_falsificatio import fixture as hyp

def fixture():
    h=herm();p=h["propagation"];c=p["chronology"];l=lab();f=hyp()
    # Both additional synthetic modules cite the same fixture source ID;
    # explicitly bind them to one source record in the unified registry.
    sources=c["sources"]+[l["sources"][0]]
    return dict(schema="lf.skywatch.synthesis.v1",case_id="synthetic-case",sources=sources,claims=c["claims"],
                chronology={k:c[k] for k in ("events","relations")},propagation={k:p[k] for k in ("mentions","transmissions")},
                hermeneutica={k:h[k] for k in ("snapshots","annotations","proposals")},
                correlation=dict(dependencies=[],comparisons=[]),
                laboratory=dict(measurements=l["measurements"]),
                hypothesis_review={k:f[k] for k in ("hypotheses","tests","results")},limitations=["Synthetic fixture"])
class SynthesisTests(unittest.TestCase):
    def test_all_modules(self):
        r=audit(fixture());self.assertEqual(len(r["coverage"]),7)
        self.assertEqual(r["coverage"]["hermeneutica"]["records"],1)
        self.assertEqual(r["coverage"]["laboratory"]["records"],1)
        self.assertEqual(r["coverage"]["hypothesis_review"]["records"],1)
    def test_empty_vs_absent(self):
        f=fixture();f["laboratory"]=None;r=audit(f)
        self.assertEqual(r["coverage"]["laboratory"]["state"],"not-supplied")
        self.assertEqual(r["coverage"]["chronology"]["state"],"empty")
        self.assertEqual(r["coverage"]["correlation"]["state"],"empty")
    def test_missing_dependency(self):
        f=fixture();f["chronology"]=None
        with self.assertRaises(ValueError):audit(f)
    def test_missing_propagation(self):
        f=fixture();f["propagation"]=None
        with self.assertRaises(ValueError):audit(f)
    def test_no_shadow_source_registry(self):
        f=fixture();f["laboratory"]["sources"]=[]
        with self.assertRaises(ValueError):audit(f)
    def test_unknown_source(self):
        f=fixture();f["sources"].pop()
        with self.assertRaises(ValueError):audit(f)
    def test_private(self):
        f=fixture();f["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_deterministic(self):
        f=fixture();self.assertEqual(audit(f),audit(copy.deepcopy(f)))
        self.assertEqual(audit(f)["input_sha256"],digest(f))
    def test_hash_changes(self):
        f=fixture();r=audit(f);f["limitations"].append("Additional limitation")
        self.assertNotEqual(r["input_sha256"],audit(f)["input_sha256"])
    def test_no_raw_text(self):
        f=fixture();r=str(audit(f))
        self.assertNotIn(f["hermeneutica"]["snapshots"][0]["text"],r)
        self.assertNotIn(f["hermeneutica"]["proposals"][0]["text"],r)
        self.assertNotIn("Synthetic fixture",r)
    def test_duplicate_json_field(self):
        with self.assertRaises(ValueError):load(b'{"x":1,"x":2}')
    def test_nonfinite_json(self):
        with self.assertRaises(ValueError):load(b'{"x":NaN}')
    def test_no_global_score(self):
        r=audit(fixture());self.assertEqual(r["review_status"],"human-review-required")
        self.assertNotIn("score",r)
    def test_failed_module_not_passed(self):
        f=fixture();f["laboratory"]["measurements"][0]["value"]=-1
        with self.assertRaises(ValueError):audit(f)
    def test_only_claims(self):
        f=fixture()
        for k in ("chronology","propagation","hermeneutica","correlation","laboratory","hypothesis_review"):f[k]=None
        r=audit(f);self.assertEqual(sum(v["state"]=="not-supplied" for v in r["coverage"].values()),6)
    def test_review_queues(self):
        r=audit(fixture());self.assertIn("claims-without-citations",r["review_queues"]["claims"])
        self.assertIn("hermeneutica",r["review_queues"])
    def test_missing_limitations(self):
        f=fixture();f["limitations"]=[]
        with self.assertRaises(ValueError):audit(f)
if __name__=="__main__":unittest.main()
