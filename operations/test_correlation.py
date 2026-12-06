import unittest
from operations.correlation import audit
from operations.test_propagation import fixture as graph

def fixture():
    p=graph()
    p["chronology"]["claims"][0]["evidence"]=[dict(source_id=s,relation="supports" if s!="translation" else "contradicts",locator="p. 1") for s in ("primary","copy","translation","unknown")]
    return dict(schema="lf.skywatch.correlation.v1",propagation=p,dependencies=[],comparisons=[])
def pair(f,a,b):
    return next(x for x in audit(f)["claims"][0]["pairs"] if {x["a"],x["b"]}=={a,b})
def assessment(a,b,independence="independent-as-assessed",comparability="comparable"):
    return dict(claim_id="c1",a=a,b=b,basis_source_id="primary",locator="p. 2",independence=independence,comparability=comparability,limitations=["Synthetic assessment"])
def dependency(a,b):
    return dict(claim_id="c1",a=a,b=b,basis_source_id="primary",locator="p. 3",kind="shared-dataset")
class CorrelationTests(unittest.TestCase):
    def test_graph_dependence(self):
        f=fixture();r=audit(f)["claims"][0]
        self.assertEqual(r["citation_sources"],4)
        self.assertEqual(r["dependency_clusters"],[["copy","primary","translation"],["unknown"]])
        self.assertEqual(pair(f,"primary","translation")["dependency_state"],"dependency-linked")
    def test_unknown_not_independent(self):
        self.assertEqual(pair(fixture(),"primary","unknown")["dependency_state"],"unknown")
    def test_conflicting_assessment(self):
        f=fixture();f["comparisons"]=[assessment("primary","copy")]
        self.assertIn("independence-conflict-review",pair(f,"primary","copy")["review_flags"])
    def test_opposing_comparable(self):
        f=fixture();f["comparisons"]=[assessment("primary","translation")]
        self.assertIn("opposing-evidence-review",pair(f,"primary","translation")["review_flags"])
    def test_no_conflict_without_comparability(self):
        self.assertNotIn("opposing-evidence-review",pair(fixture(),"primary","translation")["review_flags"])
    def test_declared_independence(self):
        f=fixture();f["propagation"]["transmissions"]=[];f["comparisons"]=[assessment("primary","copy")]
        self.assertEqual(pair(f,"primary","copy")["dependency_state"],"independence-declared")
    def test_no_independence_with_unknown(self):
        f=fixture();f["comparisons"]=[assessment("primary","unknown")]
        self.assertEqual(pair(f,"primary","unknown")["dependency_state"],"unknown")
    def test_dependency_path(self):
        f=fixture();f["dependencies"]=[dependency("translation","unknown")]
        r=pair(f,"primary","unknown")
        self.assertEqual(r["dependency_state"],"dependency-linked")
        self.assertEqual(r["dependency_reasons"],["indirect-dependency-path"])
    def test_same_url(self):
        f=fixture();f["propagation"]["transmissions"]=[];s=f["propagation"]["chronology"]["sources"];s[1]["url"]=s[0]["url"]
        self.assertIn("same-source-url",pair(f,"primary","copy")["dependency_reasons"])
    def test_same_origin(self):
        f=fixture();f["propagation"]["transmissions"]=[];s=f["propagation"]["chronology"]["sources"];s[1]["origin_group"]=s[0]["origin_group"]
        self.assertIn("same-declared-origin",pair(f,"primary","copy")["dependency_reasons"])
    def test_context_excluded(self):
        f=fixture();f["propagation"]["chronology"]["claims"][0]["evidence"][-1]["relation"]="context"
        r=audit(f)["claims"][0];self.assertEqual(r["citation_sources"],3);self.assertEqual(r["context_sources"],1)
    def test_duplicate_pair(self):
        f=fixture();f["comparisons"]=[assessment("primary","copy"),assessment("copy","primary")]
        with self.assertRaises(ValueError):audit(f)
    def test_missing_basis(self):
        f=fixture();f["dependencies"]=[dict(dependency("primary","copy"),locator="")]
        with self.assertRaises(ValueError):audit(f)
    def test_mixed_stance(self):
        f=fixture();f["propagation"]["chronology"]["claims"][0]["evidence"].append(dict(source_id="primary",relation="contradicts",locator="p. 4"))
        self.assertEqual(audit(f)["claims"][0]["mixed_stance_sources"],["primary"])
    def test_private(self):
        f=fixture();f["propagation"]["chronology"]["sources"][0]["visibility"]="private"
        with self.assertRaises(ValueError):audit(f)
    def test_no_truth_score(self):
        self.assertIn("No truth score",audit(fixture())["scope"])
if __name__=="__main__":unittest.main()
