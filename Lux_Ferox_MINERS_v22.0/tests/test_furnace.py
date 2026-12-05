import copy,json,tempfile,unittest,sqlite3
from pathlib import Path
import registry
from concentrator import engine as c
from blast_furnace import engine as f
from test_concentrator import record,batch

class FurnaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.a=record('Synthetic heat storage conversion','a'); self.b=record('Synthetic heat transmission storage','b'); self.q=record('Isolated material','q',route='quarantine'); self.r=record('Failed trial','r',route='residue',status='refuted')
        registry.ingest(batch([self.a,self.b,self.q,self.r]),self.root/'reg'); self.path=Path(c.run(self.root/'c',self.root/'reg')['snapshot']); self.data=f.snapshot(self.path)
        self.aid=f.sha(self.a); self.bid=f.sha(self.b); self.qid=f.sha(self.q)
        self.d={'schema':'furnace.declarations.v1','ports':[],'equations':[],'dependencies':[]}
    def tearDown(self): self.tmp.cleanup()
    def port(self,rid,direction,unit='W',lo='10',hi='20',**kw): return dict(record_id=rid,direction=direction,quantity='power',domain='thermal',conditions='fixture',unit=unit,minimum=lo,maximum=hi,pointer='p1',**kw)
    def eq(self,rid,co,constant='2',scope='dimensionless fixture'): return dict(record_id=rid,scope=scope,coefficients=co,constant=constant,pointer='p1')
    def dep(self,a,b): return dict(record_id=a,requires_record_id=b,relation='synthetic dependency',pointer='p1')
    def test_candidate_only(self):
        r=f.fuse(self.data); self.assertEqual(len(r['primitives']),2); self.assertEqual(r['metrics']['validated_primitives'],0); self.assertTrue(all(p['state']=='CANDIDATE_UNVERIFIED' for p in r['primitives'])); self.assertEqual(len(r['isolation']),1)
    def test_evidence_kept(self):
        r=f.fuse(self.data); self.assertEqual({i['record_id'] for p in r['primitives'] for i in p['evidence']},{self.aid,self.bid}); self.assertTrue(all(p['independence']=='NOT_ESTABLISHED' for p in r['primitives']))
    def test_interface(self):
        self.d['ports']=[self.port(self.aid,'output','kW','0.01','0.02'),self.port(self.bid,'input')]; r=f.fuse(self.data,self.d); self.assertEqual(r['metrics']['edges']['INTERFACE_OVERLAP'],1)
    def test_mismatch(self):
        self.d['ports']=[self.port(self.aid,'output'),self.port(self.bid,'input','W','21','22')]; r=f.fuse(self.data,self.d); self.assertTrue(any(x['kind']=='interface_mismatch' for x in r['terril']))
    def test_unknown_conditions(self):
        p=self.port(self.aid,'output'); p['conditions']='unknown'; self.d['ports']=[p]; r=f.fuse(self.data,self.d); self.assertFalse(r['ports']); self.assertTrue(any(x['kind']=='unresolved_declaration' for x in r['terril']))
    def test_domain_not_equivalent(self):
        p=self.port(self.bid,'input'); p['domain']='electrical'; self.d['ports']=[self.port(self.aid,'output'),p]; self.assertNotIn('INTERFACE_OVERLAP',f.fuse(self.data,self.d)['metrics']['edges'])
    def test_equations(self):
        self.d['equations']=[self.eq(self.aid,{'x':'1','y':'-2'}),self.eq(self.bid,{'x':'-2','y':'4'},'-4')]; self.assertEqual(f.fuse(self.data,self.d)['metrics']['edges']['AFFINE_EQUIVALENCE'],1)
    def test_different_scope(self):
        self.d['equations']=[self.eq(self.aid,{'x':'1'}),self.eq(self.bid,{'x':'1'},scope='other')]; self.assertNotIn('AFFINE_EQUIVALENCE',f.fuse(self.data,self.d)['metrics']['edges'])
    def test_cycle(self):
        self.d['dependencies']=[self.dep(self.aid,self.bid),self.dep(self.bid,self.aid)]; self.assertTrue(any(x['kind']=='dependency_cycle' for x in f.fuse(self.data,self.d)['terril']))
    def test_quarantine(self):
        self.d['ports']=[self.port(self.qid,'input')]; self.assertRaises(ValueError,f.fuse,self.data,self.d)
    def test_invalid_ref(self):
        self.d['ports']=[self.port('x','input')]; self.assertRaises(ValueError,f.fuse,self.data,self.d)
    def test_rebuild_tamper(self):
        d=copy.deepcopy(self.data); d['groups'][0]['families']=['invented']; p=f.persist(self.root/'bad',d); self.assertRaises(ValueError,f.snapshot,p)
    def test_outbox(self):
        out=self.root/'queue.db'; a=f.run(self.path,self.root/'f',outbox=out); b=f.run(self.path,self.root/'f',outbox=out); self.assertGreater(a['outbox_inserted'],0); self.assertEqual(b['outbox_inserted'],0); self.assertTrue(f.verify(a['snapshot'],self.path)); c=sqlite3.connect(out); rows=c.execute('SELECT payload FROM furnace_outbox').fetchall(); c.close(); self.assertNotIn(self.qid,str(rows))
    def test_output_tamper(self):
        a=f.run(self.path,self.root/'f'); p=Path(a['snapshot']); p.write_bytes(p.read_bytes()+b' '); self.assertFalse(f.verify(p,self.path)); self.assertRaises(ValueError,f.run,self.path,self.root/'f')
    def test_duplicate_decl(self):
        p=self.port(self.aid,'output'); self.d['ports']=[p,p]; self.assertRaises(ValueError,f.fuse,self.data,self.d)
if __name__=='__main__': unittest.main()
