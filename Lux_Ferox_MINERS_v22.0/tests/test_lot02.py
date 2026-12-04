import copy, json, sqlite3, tempfile, unittest
from pathlib import Path
import registry as r
ROOT=Path(__file__).resolve().parents[1]
OLD={'tech','science','code','patent','legacy','failure'}
NEW={'math','material','energy','bio','process','robotics','frontier','resource','data'}
class Lot02Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.store=Path(self.tmp.name)
        self.old=(ROOT/'examples/synthetic.batch.json').read_bytes()
    def tearDown(self): self.tmp.cleanup()
    def test_exact_catalog(self):
        self.assertEqual(set(r.SCHEMA['properties']['miner']['enum']),{k+'-miner' for k in OLD|NEW})
    def test_skill_catalog(self):
        files=list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual({p.parent.name for p in files},{k+'-miner' for k in OLD|NEW})
        for p in files:
            t=p.read_text(); self.assertIn('name: '+p.parent.name+'\n',t); self.assertIn('miner.batch.v1',t)
    def test_nine_fixtures(self):
        self.assertEqual({p.stem.split('.')[0] for p in (ROOT/'examples/lot02').glob('*.json')},NEW)
        for k in NEW:
            x=r.load((ROOT/'examples/lot02'/f'{k}.batch.json').read_bytes()); r.validate(x)
            self.assertEqual(x['miner'],k+'-miner'); self.assertEqual(x['records'][0]['route'],'residue')
    def test_all_new_ingestion_with_old(self):
        bid=r.ingest(self.old,self.store)
        for k in sorted(NEW):
            raw=(ROOT/'examples/lot02'/f'{k}.batch.json').read_bytes(); r.ingest(raw,self.store); r.ingest(raw,self.store)
        self.assertEqual(r.stats(self.store),{'batches':10,'records':10,'links':10,'routes':{'residue':10}})
        self.assertEqual(r.verify(self.store),[])
        with sqlite3.connect(self.store/'registry.sqlite3') as c:
            self.assertEqual(c.execute('SELECT raw FROM batches WHERE id=?',(bid,)).fetchone()[0],self.old)
    def test_cross_miner_provenance(self):
        x=r.load(self.old); r.ingest(self.old,self.store); x['miner']='math-miner'; r.ingest(r.canonical(x),self.store)
        self.assertEqual(r.stats(self.store)['records'],1); self.assertEqual(r.stats(self.store)['links'],2)
    def test_revaluation_is_new_record(self):
        x=r.load(self.old); r.ingest(self.old,self.store); old=r.export(self.store,'residue')[0]
        x['miner']='frontier-miner'; x['records'][0].update(route='candidate',evidence_status='observed',route_reason='SIMULATION DE TEST UNIQUEMENT')
        x['records'][0]['related_locators']=[old['record']['source']['locator']]; r.ingest(r.canonical(x),self.store)
        self.assertEqual(r.export(self.store,'residue'),[old]); self.assertEqual(len(r.export(self.store,'candidate')),1)
    def test_quarantine_separate(self):
        x=r.load(self.old); x['miner']='data-miner'; x['records'][0].update(route='quarantine',route_reason='test metadata only'); r.ingest(r.canonical(x),self.store)
        self.assertEqual(len(r.export(self.store,'quarantine')),1); self.assertEqual(r.export(self.store,'residue'),[])
    def test_refuted_rejected_all_new(self):
        for k in NEW:
            x=r.load(self.old); x['miner']=k+'-miner'; x['records'][0].update(route='candidate',evidence_status='refuted')
            with self.assertRaises(ValueError): r.validate(x)
    def test_measurement_conditions_required(self):
        x=r.load((ROOT/'examples/lot02/energy.batch.json').read_bytes()); del x['records'][0]['measurements'][0]['conditions']
        with self.assertRaises(Exception): r.validate(x)
