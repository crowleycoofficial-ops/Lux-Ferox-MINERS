import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import registry
from concentrator import engine
from concentrator.units import normalize
from autonomous_mining.engine import Autonomous
from industrial_mining.assay import characterize

def record(claim='A synthetic test of heat storage capacity',loc='a',value=1,unit='kW',route='candidate',status='unverified',conditions='fixture 20 C'):
    return {'source':{'locator':'urn:fixture:'+loc,'title':'Synthetic fixture','accessed_at':'2026-12-02T00:00:00Z','pointer':'p1','license':'not-applicable'},'claim':claim,'evidence_status':status,'route':route,'route_reason':'synthetic','functions':['storage','conversion'],'constraints':['fixture'],'next_checks':['verify'],'measurements':[{'quantity':'power','value':value,'unit':unit,'conditions':conditions}]}
def batch(records,miner='science-miner'):
    return registry.canonical({'schema_version':'miner.batch.v1','miner':miner,'query':'SYNTHETIC','records':records,'issues':[]})
class ConcentratorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.reg=self.root/'reg'; self.out=self.root/'out'; self.mine=self.root/'mine'
    def tearDown(self): self.tmp.cleanup()
    def snapshot(self):
        result=engine.run(self.out,self.reg); return json.loads(Path(result['snapshot']).read_bytes()),result
    def ingest(self,*records): registry.ingest(batch(list(records)),self.reg)
    def test_exact_group_preserves_sources(self):
        self.ingest(record(),record(claim='A synthetic  test of heat storage capacity',loc='b',value=1000,unit='W'))
        r,_=self.snapshot(); self.assertEqual(len(r['groups']),1); self.assertEqual(len(r['groups'][0]['members']),2); self.assertEqual(r['measurement_review'],[])
        self.assertEqual({m['value'] for m in r['measurements']},{'1000'}); self.assertIn('storage',r['groups'][0]['families'])
    def test_links_preserved(self):
        a=record(); self.ingest(a); registry.ingest(batch([a],'tech-miner'),self.reg); r,_=self.snapshot(); self.assertEqual(len(r['groups'][0]['members'][0]['links']),2)
    def test_no_promotion(self):
        self.ingest(record(),record(loc='b',route='residue',status='refuted'),record(loc='c',route='quarantine')); r,_=self.snapshot(); self.assertEqual(len(r['groups']),3); self.assertEqual(r['metrics']['candidate_records'],1); self.assertEqual({x['state'] for x in r['terril']},{'AVAILABLE_FOR_REASSESSMENT'}); self.assertEqual({x['state'] for x in r['isolation']},{'ISOLATED'})
    def test_lexical_never_merge(self):
        self.ingest(record(claim='A synthetic test of heat storage capacity under load'),record(claim='A synthetic test of heat storage capacity under load fails',loc='b')); r,_=self.snapshot(); self.assertEqual(len(r['groups']),2); self.assertEqual(len(r['lexical_review']),1)
    def test_difference_not_contradiction(self):
        self.ingest(record(),record(loc='b',value=2)); r,_=self.snapshot(); self.assertEqual(r['measurement_review'][0]['state'],'DIFFERENCE_REQUIRES_REVIEW')
    def test_unknown_conditions_not_compared(self):
        self.ingest(record(conditions='unknown'),record(loc='b',value=2,conditions='unknown')); r,_=self.snapshot(); self.assertEqual(r['measurement_review'],[])
    def test_unit_residue(self):
        self.ingest(record(unit='mystery')); r,_=self.snapshot(); self.assertEqual(r['metrics']['normalized_measurements'],0); self.assertEqual(r['terril'][0]['reason'],'UNSUPPORTED_OR_AMBIGUOUS_UNIT')
    def test_unit_cases(self):
        m={'quantity':'absolute temperature','value':20,'unit':'°C','conditions':'test'}; self.assertEqual(normalize(m)['value'],'293.15'); self.assertEqual(normalize(dict(m,quantity='temperature'))['state'],'UNRESOLVED'); self.assertEqual(normalize(dict(m,quantity='difference',unit='Δ°C'))['value'],'20'); self.assertEqual(normalize(dict(m,value=-300))['state'],'UNRESOLVED'); self.assertEqual(normalize(dict(m,unit='mW',value='1e-3'))['value'],'0.000001'); self.assertEqual(normalize(dict(m,unit='MW',value='1'))['value'],'1000000'); self.assertEqual(normalize(dict(m,unit='W',value='1–2'))['state'],'UNRESOLVED')
    def test_idempotence_tampering(self):
        self.ingest(record()); r,a=self.snapshot(); _,b=self.snapshot(); self.assertEqual(a,b); p=Path(a['snapshot']); self.assertTrue(engine.verify(p)); p.write_bytes(p.read_bytes()+b' '); self.assertFalse(engine.verify(p)); self.assertRaises(ValueError,self.snapshot)
    def test_input_integrity(self):
        self.ingest(record()); c=registry.connect(self.reg); c.execute("UPDATE records SET payload=?",(b'{}',)); c.commit(); c.close(); self.assertRaises(ValueError,self.snapshot)
    def test_bounds(self):
        self.ingest(record(),record(loc='b')); 
        with patch.object(engine,'MAX_RECORDS',1): self.assertRaises(ValueError,self.snapshot)
    def test_dispatch_assay_and_recovery(self):
        a=Autonomous(self.mine); d=a.e.import_bytes('local','local:fixture','UNKNOWN','text','Heat recovery'.encode('utf-16')); characterize(a.e,d); a.dispatch(); a.recover(); a.reinject(); a.close()
        r=engine.run(self.out,mining_store=self.mine); data=json.loads(Path(r['snapshot']).read_bytes()); self.assertTrue(data['pending_tasks']); self.assertEqual({t['dispatch']['kind'] for t in data['pending_tasks']},{'assay','recovery'}); self.assertEqual(data['groups'],[]); self.assertIsNone(data['metrics']['actionable_per_mib_batch'])
        self.assertTrue(all(t['state']=='AWAITING_MINER_BATCH' for t in data['pending_tasks']))
    def test_dispatch_tampering(self):
        a=Autonomous(self.mine); d=a.e.import_bytes('local','local:fixture','UNKNOWN','text',b'heat recovery'); characterize(a.e,d); a.dispatch(); h=a.db.execute('SELECT hash FROM documents').fetchone()[0]; (a.e.blobs/h).write_bytes(b'tamper'); a.close(); self.assertRaises(ValueError,engine.run,self.out,None,self.mine)
    def test_combined(self):
        self.ingest(record()); a=Autonomous(self.mine); d=a.e.import_bytes('local','local:fixture','UNKNOWN','text',b'heat recovery'); characterize(a.e,d); a.dispatch(); a.close(); result=engine.run(self.out,self.reg,self.mine); self.assertEqual(result['metrics']['records'],1); self.assertGreater(result['metrics']['pending_dispatch_tasks'],0)
if __name__=='__main__': unittest.main()
