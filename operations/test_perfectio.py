import unittest
from operations.claim_audit import check_public_url
from operations.synthesis import audit,load
from operations.perfectio import fixture,check,replay
class PerfectioTests(unittest.TestCase):
    def test_replay(self):
        r=replay();self.assertEqual(r["checks"],"passed");self.assertEqual(r["replay_runs"],2)
    def test_all_seven_modules(self):
        r=audit(fixture());check(r);self.assertEqual(len(r["coverage"]),7)
    def test_unknown_hypothesis(self):
        self.assertEqual(audit(fixture())["review_queues"]["hypothesis_review"]["untested-hypotheses"],1)
    def test_no_real_claim(self):
        self.assertEqual(replay()["fixture"],"synthetic-only")
    def test_restricted_variants(self):
        for u in ("https://drive.google.com./file","https://sub.docs.google.com/file","https://x.sharepoint.com/file","https://a.googleusercontent.com/file","https://dropbox.com/file","https://127.0.0.1/x","https://localhost/x","https://abc.internal/x","https://example.org:8080/a","https://example.org/a\nb","https://@example.org/a"):
            with self.subTest(u=u),self.assertRaises(ValueError):check_public_url(u)
    def test_public_shape(self):
        check_public_url("https://example.org/report.pdf")
        check_public_url("https://example.org:443/report.pdf")
    def test_overflow_json(self):
        with self.assertRaises(ValueError):load(b'{"x":1e999}')
    def test_fixture_tamper(self):
        f=fixture();f["hermeneutica"]["snapshots"][0]["text"]+="!"
        with self.assertRaises(ValueError):audit(f)
    def test_missing_coverage(self):
        f=fixture();f["laboratory"]=None
        with self.assertRaises(ValueError):check(audit(f))
    def test_no_excerpt_in_report(self):
        f=fixture();r=str(audit(f))
        for x in f["hermeneutica"]["snapshots"]:self.assertNotIn(x["text"],r)
if __name__=="__main__":unittest.main()
