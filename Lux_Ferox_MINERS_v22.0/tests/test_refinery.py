import copy, tempfile, unittest, sqlite3
from pathlib import Path
import registry
from concentrator import engine as c
from blast_furnace import engine as f
from refinery import engine as r
from test_concentrator import record,batch

Z=[0]*7; L=[0,1,0,0,0,0,0]; M=[1,0,0,0,0,0,0]
class RefineryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.a=record('Synthetic architected heat storage','a'); self.b=record('Synthetic biological structure transfer','b'); self.q=record('isolated','q',route='quarantine'); self.z=record('failed result','z',route='residue',status='refuted')
        registry.ingest(batch([self.a,self.b,self.q,self.z]),self.root/'reg'); self.cp=Path(c.run(self.root/'c',self.root/'reg')['snapshot']); self.fp=Path(f.run(self.cp,self.root/'f')['snapshot']); self.data=f.read(self.fp); self.aid=f.sha(self.a); self.bid=f.sha(self.b); self.dec=copy.deepcopy(r.EMPTY)
    def tearDown(self): self.tmp.cleanup()
    def profile(self,profile='biomimetic',attrs=None): return {'record_id':self.aid,'pointer':'p1','profile':profile,'attributes':attrs if attrs is not None else {k:'synthetic description' for k in r.PROFILES[profile]}}
    def model(self,rid=None,factor=1,dimensions=None):
        return {'record_id':rid or self.aid,'pointer':'p1','scope':'synthetic x,y','variables':dimensions or {'x':L,'y':L},'terms':[{'coefficient':str(factor),'coefficient_dimension':Z,'powers':{'x':2}},{'coefficient':str(-factor),'coefficient_dimension':Z,'powers':{'y':2}}]}
    def bound(self,**kw): return dict({'record_id':self.aid,'pointer':'p1','quantity':'length','conditions':'fixture','unit':'mm','minimum':'1','maximum':'2'},**kw)
    def test_no_promotion(self):
        a=r.refine(self.data); self.assertEqual(a['metrics']['scientifically_validated'],0); self.assertTrue(all(x['maturity']['level']=='T0' for x in a['primitives'])); self.assertEqual(a['isolation'],self.data['isolation'])
    def test_profiles(self):
        self.dec['profiles']=[self.profile(p) for p in r.PROFILES]; a=r.refine(self.data,self.dec); self.assertEqual(a['metrics']['profiles'],9); self.assertTrue(all(x['state']=='DECLARED_COMPLETE_UNVERIFIED' for o in a['primitives'] for x in o['profiles']))
    def test_profile_missing(self):
        self.dec['profiles']=[self.profile(attrs={'mechanism':'unknown'})]; a=r.refine(self.data,self.dec); self.assertTrue(any(x['kind']=='profile_gap' for x in a['terril']))
    def test_quarantine_not_promoted(self):
        p=self.profile(); p['record_id']=f.sha(self.q); self.dec['profiles']=[p]; self.assertRaises(ValueError,r.refine,self.data,self.dec)
    def test_dimensional(self): self.assertEqual(r.monomial_model(self.model())['dimension'],[0,2,0,0,0,0,0])
    def test_mismatch(self):
        self.dec['models']=[self.model(dimensions={'x':L,'y':M})]; a=r.refine(self.data,self.dec); self.assertEqual(a['metrics']['homogeneous_models'],0); self.assertTrue(any(x['kind']=='unresolved_models' for x in a['terril']))
    def test_polynomial_equivalence(self):
        self.dec['models']=[self.model(),self.model(self.bid,-3)]; a=r.refine(self.data,self.dec); self.assertEqual(a['metrics']['relations'],1)
    def test_scope(self):
        m=self.model(self.bid,-3); m['scope']='other'; self.dec['models']=[self.model(),m]; self.assertEqual(r.refine(self.data,self.dec)['metrics']['relations'],0)
    def test_interval(self): self.assertEqual(r.interval(self.bound())['maximum'],'1/500')
    def test_interval_invalid(self): self.assertRaises(ValueError,r.interval,self.bound(minimum='3'))
    def test_lineage_not_proof(self):
        self.dec['lineages']=[{'record_id':k,'pointer':'p1','lineage_id':'same origin'} for k in (self.aid,self.bid)]; a=r.refine(self.data,self.dec); self.assertTrue(all(x['evidence_review']['independence']=='NOT_ESTABLISHED' for x in a['primitives']))
    def test_replay(self):
        a=r.run(self.fp,self.cp,self.root/'r',outbox=self.root/'q.db'); b=r.run(self.fp,self.cp,self.root/'r',outbox=self.root/'q.db'); self.assertEqual(a['snapshot'],b['snapshot']); self.assertEqual(b['outbox_inserted'],0); self.assertTrue(r.verify(a['snapshot'],self.fp,self.cp)); self.fp.write_bytes(self.fp.read_bytes()+b' '); self.assertRaises(ValueError,r.run,self.fp,self.cp,self.root/'r')
    def test_duplicate(self):
        a=self.profile(); self.dec['profiles']=[a,a]; self.assertRaises(ValueError,r.refine,self.data,self.dec)
    def test_outbox_isolation(self):
        a=r.run(self.fp,self.cp,self.root/'r',outbox=self.root/'q.db'); db=sqlite3.connect(self.root/'q.db'); rows=db.execute('SELECT payload FROM refinery_outbox').fetchall(); db.close(); self.assertNotIn(f.sha(self.q),str(rows))
if __name__=='__main__': unittest.main()
