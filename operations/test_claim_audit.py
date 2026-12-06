import copy
import unittest
from operations.claim_audit import audit

def fixture():
    sources=[]
    for key,origin in (("primary","a"),("copy","a"),("unknown",None)):
        sources.append(dict(id=key,url="https://example.org/"+key,title=key,
            publication_date="2025-01-02",kind="primary-document" if key=="primary" else "secondary-report",
            visibility="public",origin_group=origin,origin_status="traced" if origin else "unknown"))
    return dict(schema="lf.skywatch.claims.v1",sources=sources,claims=[
        dict(id="c1",statement="An institution published a statement.",layer="institutional",
            event_date=None,status="documented-statement",limitations=["Synthetic fixture"],alternatives=[],
            evidence=[dict(source_id=s["id"],relation="supports",locator="paragraph 1") for s in sources])])
class Claims(unittest.TestCase):
    def test_derivative_sources(self):
        r=audit(fixture())["records"][0]
        self.assertEqual((r["citations"],r["traced_support_origins"],r["unknown_origin_citations"]),(3,1,1))
    def test_no_physical_promotion(self):
        f=fixture();f["claims"][0]["layer"]="physical"
        with self.assertRaises(ValueError):audit(f)
    def test_no_private(self):
        for k,v in (("visibility","private"),("url","https://drive.google.com/file/d/example")):
            f=fixture();f["sources"][0][k]=v
            with self.assertRaises(ValueError):audit(f)
    def test_missing_locator(self):
        f=fixture();f["claims"][0]["evidence"][0]["locator"]=""
        with self.assertRaises(ValueError):audit(f)
    def test_unknown_origin(self):
        f=fixture();f["sources"][2]["origin_group"]="invented"
        with self.assertRaises(ValueError):audit(f)
    def test_no_automatic_truth(self):
        f=fixture();f["claims"][0]["status"]="confirmed"
        with self.assertRaises(ValueError):audit(f)
    def test_unknown_date(self):
        f=fixture();f["sources"][0]["publication_date"]="2025"
        with self.assertRaises(ValueError):audit(f)
    def test_opposing_origin(self):
        f=fixture();f["claims"][0]["evidence"][1]["relation"]="contradicts"
        self.assertEqual(audit(f)["records"][0]["opposing_origin_overlap"],1)
    def test_required_limitations(self):
        f=fixture();f["claims"][0]["limitations"]=[]
        with self.assertRaises(ValueError):audit(f)
if __name__=="__main__":unittest.main()
