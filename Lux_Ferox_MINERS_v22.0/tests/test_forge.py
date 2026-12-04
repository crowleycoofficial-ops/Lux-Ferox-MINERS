import copy,json,sqlite3,tempfile,unittest
from pathlib import Path
from fractions import Fraction as Q
from stockpile import demo as sd, engine as s
from tech_forge import engine as e
from blast_furnace import engine as f

class ForgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name); cls.paths=sd.prepare(cls.root); cls.db=cls.root/'stock.db'; cls.sid=s.ingest(cls.db,*cls.paths)['snapshot_id']; cls.reqpath=Path(__file__).resolve().parents[1]/'examples/lot12/request.json'; cls.req=f.read(cls.reqpath); cls.result=e.design(cls.db,cls.sid,cls.req)
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_counts(self):
        self.assertEqual(self.result['metrics'],{'variants':9,'model_feasible':4,'pareto':3,'dossiers':3,'residues':6,'experimentally_validated':0})
    def test_replay(self): self.assertEqual(self.result,e.design(self.db,self.sid,self.req))
    def test_constraints(self):
        for c in self.result['concepts']:
            u=Q(c['prediction']['u_panel_W_m2K'][1]); m=Q(c['prediction']['mass_kg'][1]); self.assertEqual(not c['failed_constraints'],u<=Q(3,2) and m<=15)
    def test_provenance(self):
        snap=s.get_snapshot(self.db,self.sid); entries={x['version_id']:x for x in s.derive(snap['refinery'],snap['alloy'])}
        for c in self.result['concepts']:
            self.assertEqual(entries[c['alloy_version']]['kind'],'alloy'); self.assertEqual(len(c['property_versions']),2)
            for k in c['property_versions']: self.assertEqual(entries[k]['parents'],[c['alloy_version']])
    def test_nomenclature(self):
        for d in self.result['dossiers']:
            self.assertEqual(sum(Q(p['volume_m3']) for p in d['bill_of_materials']),Q(d['concept']['thickness_m'])*Q(d['concept']['area_m2']))
            self.assertEqual(d['resource_plan']['cost'],'UNKNOWN'); self.assertTrue(d['biomimetic_reference']); self.assertEqual(d['state'],'CONCEPT_ONLY_NOT_READY_FOR_FABRICATION')
    def test_pareto(self):
        self.assertEqual({d['concept_id'] for d in self.result['dossiers']},set(self.result['pareto_ids']))
        self.assertEqual(len([r for r in self.result['terril'] if r['kind']=='dominated_for_this_request']),1)
    def test_conditions(self):
        r={**self.req,'conditions':'different valid conditions'}; x=e.design(self.db,self.sid,r); self.assertEqual(x['metrics']['variants'],0); self.assertEqual(len(x['terril']),4)
    def test_empty_feasible(self):
        r={**self.req,'max_mass_kg':'1'}; x=e.design(self.db,self.sid,r); self.assertEqual(x['dossiers'],[]); self.assertTrue(any(y['kind']=='no_feasible_candidate' for y in x['terril']))
    def test_invalid_requests(self):
        for r in ({**self.req,'area_m2':'0'},{**self.req,'purpose':'unsupported'},{**self.req,'thicknesses_m':['1/10','0.1']},{**self.req,'conditions':'unknown'},{**self.req,'extra':1}):
            with self.subTest(r=r),self.assertRaises(ValueError): e.design(self.db,self.sid,r)
    def test_outbox(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'outbox.db'; self.assertEqual(e.queue(p,self.result),9); self.assertEqual(e.queue(p,self.result),0)
            with sqlite3.connect(p) as db:
                rows=[json.loads(r[0]) for r in db.execute('SELECT payload FROM forge_outbox')]; self.assertEqual(sum(x['kind']=='workshop' for x in rows),3); self.assertEqual(sum(x['kind']=='terril' for x in rows),6)
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(e.run(self.db,self.sid,self.reqpath,t)['snapshot']); self.assertTrue(e.verify(p,self.db,self.sid,self.reqpath)); p.write_bytes(b'{}'); self.assertFalse(e.verify(p,self.db,self.sid,self.reqpath))
    def test_corrupt_index(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'copy.db'
            with sqlite3.connect(self.db) as src,sqlite3.connect(p) as dst: src.backup(dst); dst.execute('DELETE FROM memberships WHERE rowid IN (SELECT rowid FROM memberships LIMIT 1)')
            with self.assertRaises(ValueError): e.design(p,self.sid,self.req)
    def test_scaling(self):
        r={**self.req,'area_m2':'2','max_mass_kg':'30'}; x=e.design(self.db,self.sid,r); old={(c['alloy_version'],c['thickness_m']):c for c in self.result['concepts']}
        for c in x['concepts']:
            o=old[c['alloy_version'],c['thickness_m']]; self.assertEqual(c['prediction']['u_panel_W_m2K'],o['prediction']['u_panel_W_m2K']); self.assertEqual(Q(c['prediction']['mass_kg'][1]),2*Q(o['prediction']['mass_kg'][1]))
if __name__=='__main__': unittest.main()
