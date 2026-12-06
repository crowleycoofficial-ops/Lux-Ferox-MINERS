import hashlib,json,unittest
from operations.collect_archiva import validate,EXCHANGE
def fixture():
    return dict(schema="lf.archiva-publica.exchange.v1",scope="References only",records=[dict(id="demo",title="Synthetic public report",institution="NARA",country="US",accession="TEST",edition="2025",release="official-publication",release_date=None,source_url="https://www.archives.gov/test/report.pdf",status="reference-only",coverage="metadata-only",evidence_scope="bibliographic-only")])
def inputs(p):
    raw=json.dumps(p).encode()
    return raw,json.dumps(dict(algorithm="SHA-256",files=[dict(path=EXCHANGE,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))])).encode()
class ArchiveExchangeTests(unittest.TestCase):
    def test_reference(self):
        r=validate(*inputs(fixture()));self.assertEqual(r["total"],1);self.assertEqual(r["promotion"],"none")
    def test_tamper(self):
        raw,m=inputs(fixture())
        with self.assertRaises(ValueError):validate(raw+b" ",m)
    def test_private_url(self):
        f=fixture();f["records"][0]["source_url"]="https://drive.google.com/test/file"
        with self.assertRaises(ValueError):validate(*inputs(f))
    def test_promotion(self):
        f=fixture();f["records"][0]["evidence_scope"]="verified"
        with self.assertRaises(ValueError):validate(*inputs(f))
    def test_text_rejected(self):
        f=fixture();f["records"][0]["text"]="Synthetic text"
        with self.assertRaises(ValueError):validate(*inputs(f))
    def test_duplicate(self):
        f=fixture();f["records"]*=2
        with self.assertRaises(ValueError):validate(*inputs(f))
    def test_revocation_by_snapshot_replacement(self):
        f=fixture();f["records"]=[]
        self.assertEqual(validate(*inputs(f))["records"],{})
if __name__=="__main__":unittest.main()
