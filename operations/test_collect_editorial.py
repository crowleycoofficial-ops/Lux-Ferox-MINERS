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
