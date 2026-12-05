import tempfile,unittest,sqlite3
from pathlib import Path
from stockpile import engine as s
from stockpile.demo import prepare,demo
from blast_furnace import engine as f
from refinery import engine as r
from alloy_lab import engine as a
import registry

class StockpileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.paths=prepare(self.root); self.db=self.root/'stock.db'; self.first=s.ingest(self.db,*self.paths); self.sid=self.first['snapshot_id']; self.cond=f.read(self.paths[0])['studies'][0]['declaration']['conditions']
    def tearDown(self): self.tmp.cleanup()
    def test_inventory(self): self.assertEqual(self.first['entries'],25); self.assertEqual(len([v for v in self.first['kinds'].values() if v]),11)
    def test_idempotence(self):
        x=s.ingest(self.db,*self.paths); self.assertEqual((x['new_entries'],x['new_snapshots']),(0,0)); self.assertEqual(x['snapshot_id'],self.sid)
    def test_candidate_states(self):
        rows=s.search(self.db,self.sid,kind='alloy'); self.assertEqual(len(rows),3); self.assertTrue(all(x['state']=='MODEL_FEASIBLE_UNVERIFIED' for x in rows))
    def test_residuals_and_isolation(self):
        x=s.get_snapshot(self.db,self.sid); self.assertEqual(len(x['alloy']['terril']),8); self.assertEqual(len(x['alloy']['isolation']),1); self.assertFalse(any(y['state']=='MODEL_REJECTED' for y in s.search(self.db,self.sid)))
    def test_exact_bounds(self):
        rows=s.search(self.db,self.sid,kind='property',quantity='conductivity_W_mK',unit='W/(m·K)',conditions=self.cond,maximum='0.13'); self.assertEqual(len(rows),1); self.assertEqual(rows[0]['payload']['maximum'],'2/17')
    def test_conditions_and_units(self):
        for k,v in [('conditions','different'),('unit','W')]:
            args={'kind':'property','quantity':'conductivity_W_mK','unit':'W/(m·K)','conditions':self.cond,'maximum':'1'}; args[k]=v; self.assertEqual(s.search(self.db,self.sid,**args),[])
    def test_missing_context(self): self.assertRaises(ValueError,s.search,self.db,self.sid,kind='property',maximum='1')
    def test_reversed_query(self): self.assertRaises(ValueError,s.search,self.db,self.sid,kind='property',quantity='k',unit='W',conditions='test',minimum='2',maximum='1')
    def test_interface(self): self.assertTrue(s.search(self.db,self.sid,kind='interface',direction='output'))
    def test_libraries(self):
        for kind in ('bio_pattern','material','topology','model','resource'): self.assertTrue(s.search(self.db,self.sid,kind=kind))
    def test_parents(self):
        rows=s.search(self.db,self.sid); ids={x['version_id'] for x in rows}; self.assertTrue(all(set(x['parents'])<=ids for x in rows))
    def test_history(self):
        x=s.search(self.db,self.sid,kind='primitive')[0]; self.assertEqual(s.history(self.db,'primitive',x['logical_id'])[0]['entry'],x)
    def test_version_history(self):
        ap,rp,fp,cp,fd,rd,ad=self.paths; dec=f.read(rd); dec['profiles'][0]['attributes']['geometry']='changed synthetic geometry'; newrd=self.root/'changed.json'; newrd.write_bytes(registry.canonical(dec)); nr=r.run(fp,cp,self.root/'r',fd,newrd)['snapshot']; na=a.run(nr,fp,cp,self.root/'a',fd,newrd,ad)['snapshot']; new=s.ingest(self.db,na,nr,fp,cp,fd,newrd,ad); self.assertNotEqual(new['snapshot_id'],self.sid); x=s.search(self.db,self.sid,kind='primitive')[0]; h=s.history(self.db,'primitive',x['logical_id']); self.assertEqual(len(h),2); self.assertEqual(s.verify(self.db),[])
    def test_verify(self): self.assertEqual(s.verify(self.db),[])
    def test_index_tamper(self):
        with sqlite3.connect(self.db) as db: db.execute("UPDATE entries SET kind='bogus' WHERE id=(SELECT min(id) FROM entries)")
        self.assertIn('entry index mismatch',s.verify(self.db))
    def test_missing_membership(self):
        with sqlite3.connect(self.db) as db: db.execute('DELETE FROM memberships WHERE entry=(SELECT min(entry) FROM memberships)')
        self.assertIn('membership mismatch',s.verify(self.db))
    def test_upstream_tamper(self):
        p=Path(self.paths[0]); p.write_bytes(p.read_bytes()+b' '); self.assertRaises(ValueError,s.ingest,self.db,*self.paths)
    def test_unknown_snapshot(self): self.assertRaises(ValueError,s.search,self.db,'missing')
    def test_benchmark(self): self.assertEqual(demo(self.root/'demo')['integrity_errors'],[])
if __name__=='__main__': unittest.main()
