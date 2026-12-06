import copy
import json
import unittest
from operations import skywatch_sources as s
class SourceTests(unittest.TestCase):
    def setUp(self):
        self.payload=json.loads(s.PATH.read_text(encoding="utf-8"))
    def test_registry(self):
        self.assertEqual(s.validate(self.payload),5)
    def test_reject_private(self):
        for key,value in (("url","https://drive.google.com/private"),("visibility","private"),("status","VERIFIED_EVIDENCE"),("claim_validation","confirmed")):
            p=copy.deepcopy(self.payload);p["records"][0][key]=value
            with self.assertRaises(ValueError):s.validate(p)
    def test_duplicate(self):
        self.payload["records"].append(self.payload["records"][0])
        with self.assertRaises(ValueError):s.validate(self.payload)
    def test_searches(self):
        self.assertEqual(len(set(s.SEARCHES)),4)
        self.assertTrue(all(x[0] in {"crossref","openalex"} for x in s.SEARCHES))
if __name__=="__main__":unittest.main()
