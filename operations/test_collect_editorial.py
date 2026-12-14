import hashlib
import json
import unittest
from operations import collect_editorial as c

class EditorialTests(unittest.TestCase):
    def fixture(self):
        url=c.SOURCE+"/p/example"
        row={"id":"substack-"+hashlib.sha256(url.encode()).hexdigest()[:20],"source":url,"title":"Test","date":"2026-01-01","topics":["science"],"coverage":"full-text","text_sha256":"a"*64,"reference_count":0,"status":"author-editorial-unreviewed","evidence_scope":"editorial-only"}
        return {"schema":"lf.miners.editorial.v1","source":c.SOURCE,"records":[row]}
    def pack(self,p):
        raw=json.dumps(p).encode()
        manifest=json.dumps({"algorithm":"SHA-256","files":[{"path":"substack-miners.json","sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}]}).encode()
        return raw,manifest
    def test_import(self):
        result=c.validate(*self.pack(self.fixture()))
        self.assertEqual(result["total"],1)
        self.assertEqual(result["promotion"],"none")
    def with_erratum(self):
        p=self.fixture(); row=p["records"][0]
        row.update(text_scope="historical-original",erratum={
            "id":"test-correction","date":"2026-12-13","status":"corrected",
            "title":{"fr":"Erratum","en":"Correction"},
            "text":{"fr":"Texte corrigé.","en":"Corrected text."},
            "sources":[{"title":"Public source","url":"https://example.org/correction"}],
        })
        return p,row
    def test_preserve_erratum_without_promotion(self):
        p,row=self.with_erratum()
        for status in ("corrected","awaiting-author-confirmation"):
            with self.subTest(status=status):
                row["erratum"]["status"]=status
                result=c.validate(*self.pack(p))
                self.assertEqual(result["records"][row["id"]],row)
                self.assertEqual(result["promotion"],"none")
    def test_reject_partial_or_unknown_extension(self):
        for key in ("text_scope","erratum","unknown"):
            with self.subTest(key=key):
                p,row=self.with_erratum()
                if key=="unknown": row[key]=True
                else: del row[key]
                with self.assertRaises(ValueError):c.validate(*self.pack(p))
    def test_reject_malformed_erratum(self):
        mutations=[
            lambda row: row.update(text_scope="corrected"),
            lambda row: row.update(coverage="metadata",text_sha256=None),
            lambda row: row["erratum"].update(status="verified"),
            lambda row: row["erratum"].update(date="2026-02-31"),
            lambda row: row["erratum"]["text"].pop("fr"),
            lambda row: row["erratum"]["sources"][0].update(url="javascript:alert(1)"),
            lambda row: row.update(evidence_scope="verified"),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                p,row=self.with_erratum(); mutate(row)
                with self.assertRaises(ValueError):c.validate(*self.pack(p))
    def test_tampering(self):
        raw,manifest=self.pack(self.fixture())
        with self.assertRaises(ValueError):c.validate(raw+b" ",manifest)
    def test_no_promotion(self):
        p=self.fixture();p["records"][0]["evidence_scope"]="verified"
        with self.assertRaises(ValueError):c.validate(*self.pack(p))
    def test_duplicate(self):
        p=self.fixture();p["records"]*=2
        with self.assertRaises(ValueError):c.validate(*self.pack(p))
if __name__=="__main__":unittest.main()
