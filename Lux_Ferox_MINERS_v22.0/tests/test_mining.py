import json,tempfile,unittest
from pathlib import Path
from mining.engine import Engine, MAX_BYTES, NoRedirect
from mining.sources import url_for,parse
import registry

def response(data,extra=None): return 200,{'Content-Type':'application/json',**(extra or {})},json.dumps(data).encode()
DATA={'message':{'items':[{'title':['Heat recovery'],'DOI':'10.0000/example'},{'title':['Incomplete']}]}}
class MiningTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.now=1000; self.calls=[]; self.answer=response(DATA,{'ETag':'"v1"'}); self.e=Engine(self.tmp.name,self.fetch,lambda:self.now)
    def tearDown(self): self.e.close(); self.tmp.cleanup()
    def fetch(self,url,headers,timeout): self.calls.append((url,headers,timeout)); return self.answer
    def add(self,source='crossref',query='heat recovery'): return self.e.add(source,query,3,60)
    def test_offline(self): self.add(); self.assertEqual(self.e.tick()['due'],1); self.assertFalse(self.calls)
    def test_idempotent_job(self): self.assertEqual(self.add(),self.add()); self.assertEqual(self.e.stats()['jobs'],1)
    def test_routes_and_provenance(self):
        self.add(); self.assertEqual(self.e.tick(True)['results'][0]['status'],'ok'); ore=self.e.export('ore'); tail=self.e.export('tailings'); self.assertEqual(len(ore),1); self.assertEqual(len(tail),1); self.assertEqual(ore[0]['snapshot_sha256'],tail[0]['snapshot_sha256']); self.assertEqual(self.e.verify(),[])
    def test_304(self):
        self.add(); self.e.tick(True); self.now+=60; self.answer=(304,{},b''); self.assertEqual(self.e.tick(True)['results'][0]['status'],'not_modified'); self.assertEqual(self.calls[-1][1]['If-None-Match'],'"v1"'); self.assertEqual(self.e.stats()['snapshots'],1)
    def test_304_missing(self): self.add(); self.answer=(304,{},b''); self.assertEqual(self.e.tick(True)['results'][0]['status'],'error')
    def test_unchanged_200(self): self.add(); self.e.tick(True); self.now+=60; self.e.tick(True); self.assertEqual(self.e.stats()['snapshots'],1); self.assertEqual(len(self.e.export('ore')),1)
    def test_retry_and_rate_limit(self):
        self.add(); self.add(query='other'); self.answer=(429,{'Retry-After':'120'},b''); self.assertEqual(self.e.tick(True)['requests'],1); self.now+=60; self.assertEqual(self.e.tick(True)['requests'],0); self.now+=60; self.assertEqual(self.e.tick(True)['requests'],1)
    def test_rate_limit_normal(self): self.add(); self.add(query='other'); self.assertEqual(self.e.tick(True)['requests'],1); self.now+=2; self.assertEqual(self.e.tick(True)['requests'],1)
    def test_bad_json(self): self.add(); self.answer=(200,{'Content-Type':'application/json'},b'{'); self.assertEqual(self.e.tick(True)['results'][0]['status'],'error'); self.assertEqual(self.e.stats()['snapshots'],0)
    def test_size_cap(self): self.add(); self.answer=(200,{'Content-Type':'application/json'},b'x'*(MAX_BYTES+1)); self.assertEqual(self.e.tick(True)['results'][0]['status'],'error')
    def test_tamper(self): self.add(); self.e.tick(True); h=self.e.export('ore')[0]['snapshot_sha256']; (self.e.blobs/h).write_bytes(b'bad'); self.assertEqual(self.e.verify(),[h])
    def test_restart(self): self.add(); self.e.tick(True); self.e.close(); self.e=Engine(self.tmp.name,self.fetch,lambda:self.now); self.assertEqual(self.e.stats()['snapshots'],1); self.assertEqual(self.e.tick(True)['requests'],0)
    def test_max_jobs(self): self.add(); self.add('openalex'); self.assertEqual(self.e.tick(True,max_jobs=1)['requests'],1)
    def test_sources(self):
        self.assertIn('query=a%26b',url_for('crossref','a&b',2)); self.assertRaises(ValueError,url_for,'https://evil','a',2); self.assertRaises(ValueError,url_for,'zenodo','a',26)
        self.assertEqual(list(parse('openalex',{'results':[{'display_name':'X','id':'https://openalex.org/W1'}]}))[0]['route'],'ore'); self.assertEqual(list(parse('zenodo',{'hits':{'hits':[{'id':1,'metadata':{'title':'X'}}]}}))[0]['locator'],'https://zenodo.org/records/1')
    def test_registry_compat(self):
        root=Path(__file__).resolve().parents[1]; b=(root/'examples/synthetic.batch.json').read_bytes(); registry.ingest(b,self.tmp.name); self.add(); self.e.tick(True); self.assertEqual(registry.verify(self.tmp.name),[]); self.assertEqual(registry.stats(self.tmp.name)['records'],1)
    def test_no_redirect(self): self.assertIsNone(NoRedirect().redirect_request(None,None,None,None,None,None))
    def test_lock(self):
        with self.e.lock():
            with self.assertRaises(RuntimeError): self.e.tick(True)
