import copy, json, sqlite3, tempfile, unittest
from pathlib import Path
import registry as r
FIX=Path(__file__).resolve().parents[1]/'examples/synthetic.batch.json'
class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.store=Path(self.tmp.name); self.raw=FIX.read_bytes(); self.x=r.load(self.raw)
    def tearDown(self): self.tmp.cleanup()
    def test_schema(self): self.assertEqual(r.validate(self.x),self.x)
    def test_unknown_miner(self):
        self.x['miner']='invented'; self.assertRaises(Exception,r.validate,self.x)
    def test_bad_date(self):
        self.x['records'][0]['source']['accessed_at']='yesterday'; self.assertRaises(Exception,r.validate,self.x)
    def test_missing_source(self):
        del self.x['records'][0]['source']; self.assertRaises(Exception,r.validate,self.x)
    def test_refuted_candidate(self):
        self.x['records'][0].update(evidence_status='refuted',route='candidate'); self.assertRaises(ValueError,r.validate,self.x)
    def test_duplicate_keys(self): self.assertRaises(ValueError,r.load,b'{"x":1,"x":2}')
    def test_idempotent(self):
        self.assertEqual(r.ingest(self.raw,self.store),r.ingest(self.raw,self.store)); self.assertEqual(r.stats(self.store)['batches'],1); self.assertEqual(r.stats(self.store)['records'],1)
    def test_dedup_and_provenance(self):
        r.ingest(self.raw,self.store); self.x['query']='different'; r.ingest(r.canonical(self.x),self.store); self.assertEqual(r.stats(self.store)['records'],1); self.assertEqual(r.stats(self.store)['links'],2)
    def test_preserve_conflict(self):
        other=copy.deepcopy(self.x['records'][0]); other['claim']='Contradiction fictive'; self.x['records'].append(other); r.ingest(r.canonical(self.x),self.store); self.assertEqual(r.stats(self.store)['records'],2)
    def test_route(self):
        r.ingest(self.raw,self.store); self.assertEqual(len(r.export(self.store,'residue')),1); self.assertEqual(r.export(self.store,'candidate'),[])
    def test_invalid_no_ingestion(self):
        self.x['records'][0]['route']='trash'; self.assertRaises(Exception,r.ingest,r.canonical(self.x),self.store); self.assertFalse((self.store/'registry.sqlite3').exists())
    def test_verify(self):
        r.ingest(self.raw,self.store); self.assertEqual(r.verify(self.store),[])
    def test_tampering(self):
        r.ingest(self.raw,self.store); c=sqlite3.connect(self.store/'registry.sqlite3'); c.execute('UPDATE records SET payload=?',(b'{}',)); c.commit(); c.close(); self.assertTrue(r.verify(self.store))
    def test_all_miners(self):
        for m in r.SCHEMA['properties']['miner']['enum']:
            self.x['miner']=m; r.validate(self.x)
if __name__=='__main__': unittest.main()
