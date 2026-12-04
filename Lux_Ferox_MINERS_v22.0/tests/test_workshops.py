import copy,sqlite3,tempfile,unittest
from pathlib import Path
from fractions import Fraction as Q
from stockpile import demo as sd,engine as s
from tech_forge import engine as forge
from blast_furnace import engine as f
from digital_workshops import engine as e

class WorkshopsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name); cls.paths=sd.prepare(cls.root); cls.db=cls.root/'stock.db'; cls.sid=s.ingest(cls.db,*cls.paths)['snapshot_id']; cls.req=Path(__file__).resolve().parents[1]/'examples/lot12/request.json'; cls.outbox=cls.root/'outbox.db'; cls.forge=forge.run(cls.db,cls.sid,cls.req,cls.root/'forge',cls.outbox)['snapshot']; cls.data=f.read(cls.forge); snap=s.get_snapshot(cls.db,cls.sid); cls.entries={x['version_id']:x['payload'] for x in s.derive(snap['refinery'],snap['alloy']) if x['kind']=='alloy'}
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def run_in(self,t,n=8,outbox=None,snapshot=None):
        p=Path(t); return e.consume(self.db,self.sid,self.req,snapshot or self.forge,outbox or self.outbox,p/'output',p/'ledger.db',n)
    def test_uniform_column(self):
        for n in (1,2,8,64):
            v=e.solve_column([(Q(1,10),Q(1,5))],n); self.assertEqual(v['flux'],2); self.assertEqual(v['balance_error'],0); self.assertEqual(len(v['temperatures']),n)
    def test_series_column(self):
        v=e.solve_column([(Q(1,10),Q(1,5)),(Q(1,5),Q(2,5))],8); self.assertEqual(v['flux'],1); self.assertEqual(v['balance_error'],0)
    def test_reversed_boundary(self):
        a=e.solve_column([(Q(1),Q(2))],4,Q(0),Q(3)); self.assertEqual(a['flux'],-6); self.assertEqual(a['balance_error'],0)
    def test_parallel(self):
        d=copy.deepcopy(self.data['dossiers'][0]); d['concept']['topology']='parallel'; x=Q(1,4); decl={'phases':[{'conductivity_W_mK':['1','2']},{'conductivity_W_mK':['3','4']}]}; t=Q(d['concept']['thickness_m']); r=e.thermal(d,decl,x,8); self.assertEqual([Q(b['conductance_W_m2K']) for b in r['bounds']],[(x*a+(1-x)*b)/t for a,b in [(1,3),(2,4)]])
    def test_invalid_mesh(self):
        for n in (0,65,True):
            with self.assertRaises(ValueError): e.solve_column([(Q(1),Q(2))],n)
    def test_invalid_properties(self):
        with self.assertRaises(ValueError): e.solve_column([(Q(1),Q(0))],8)
    def test_geometry(self):
        for d in self.data['dossiers']:
            a=self.entries[d['concept']['alloy_version']]; x=Q(a['variant']['phase_1_fraction']); g=e.geometry(d,x); self.assertEqual(sum(map(Q,g['phase_volumes_m3'])),Q(d['concept']['area_m2'])*Q(d['concept']['thickness_m'])); self.assertIn('cube',g['scad']); self.assertEqual(g['side_mm_decimal'],'1000')
    def test_parallel_geometry(self):
        d=copy.deepcopy(self.data['dossiers'][0]); d['concept']['topology']='parallel'; self.assertIn('translate([L*F,0,0])',e.geometry(d,Q(1,4))['scad'])
    def test_wrong_bom(self):
        d=copy.deepcopy(self.data['dossiers'][0]); d['bill_of_materials'][0]['volume_m3']='1'; a=self.entries[d['concept']['alloy_version']];
        with self.assertRaises(ValueError): e.execute(d,a,8)
    def test_model_discrepancy(self):
        d=copy.deepcopy(self.data['dossiers'][0]); d['concept']['prediction']['u_panel_W_m2K'][0]='999'; a=self.entries[d['concept']['alloy_version']]; self.assertEqual(e.execute(d,a,8)['state'],'MODEL_DISCREPANCY')
    def test_replay_and_receipts(self):
        with tempfile.TemporaryDirectory() as t:
            a=self.run_in(t); b=self.run_in(t); self.assertEqual(a['receipts_inserted'],9); self.assertEqual(b['receipts_inserted'],0); self.assertEqual(a['sha256'],b['sha256']); self.assertEqual(a['metrics'],{'dossiers_processed':3,'model_checks_passed':3,'scad_files':3,'residues':9,'physical_validations':0})
            with sqlite3.connect(Path(t)/'ledger.db') as db: self.assertEqual(db.execute('SELECT count(*) FROM workshop_receipts').fetchone()[0],9)
            with sqlite3.connect(self.outbox) as db: self.assertEqual(db.execute('SELECT count(*) FROM forge_outbox').fetchone()[0],9)
    def test_artifacts(self):
        with tempfile.TemporaryDirectory() as t:
            r=self.run_in(t); report=f.read(r['snapshot']); self.assertEqual(report['metrics']['physical_validations'],0)
            for x in report['results']:
                self.assertEqual(x['maturity'],'T0'); self.assertFalse(x['FABRICA']['fabrication_ready']); self.assertEqual(x['METROLOGIA']['mesh_refinement_absolute_error'],['0','0']); p=Path(t)/'output'/(x['MECHANICA']['scad_sha256']+'.scad'); self.assertEqual(p.read_text(),x['MECHANICA']['scad']); self.assertEqual(x['FABRICA']['total_mass_kg'],next(d['concept']['prediction']['mass_kg'] for d in self.data['dossiers'] if d['concept_id']==x['concept_id']))
    def test_missing_and_corrupt_outbox(self):
        for sql in ('DELETE FROM forge_outbox WHERE rowid=(SELECT min(rowid) FROM forge_outbox)',"UPDATE forge_outbox SET payload=x'00' WHERE rowid=(SELECT min(rowid) FROM forge_outbox)"):
            with tempfile.TemporaryDirectory() as t:
                p=Path(t)/'bad.db';
                with sqlite3.connect(self.outbox) as src,sqlite3.connect(p) as dst: src.backup(dst); dst.execute(sql)
                with self.assertRaises(ValueError): self.run_in(t,outbox=p)
    def test_tampered_snapshot(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/Path(self.forge).name; p.write_bytes(b'{}');
            with self.assertRaises(ValueError): self.run_in(t,snapshot=p)
    def test_tampered_geometry(self):
        with tempfile.TemporaryDirectory() as t:
            a=self.run_in(t); r=f.read(a['snapshot'])['results'][0]; p=Path(t)/'output'/(r['MECHANICA']['scad_sha256']+'.scad'); p.write_text('broken');
            with self.assertRaises(ValueError): self.run_in(t)
    def test_catalog(self):
        self.assertEqual(len(e.CATALOG),10); self.assertEqual(sum(v=='NOT_IMPLEMENTED' for v in e.CATALOG.values()),4)
if __name__=='__main__': unittest.main()
