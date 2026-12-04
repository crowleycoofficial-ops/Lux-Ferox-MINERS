import copy, tempfile, unittest
from pathlib import Path
from genealogia_historica import engine as h
from palaeologia import engine as p
from quaestio import engine as q
from discriminatio import engine as d
from validatio import engine as v
from validatio.campaign import demo,run,P,HistoricalWorld
from nidus_ferox.engine import sha

class HistoricalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=demo();cls.a,cls.b,cls.c,cls.d,cls.e=cls.result['report']['reports']
    def test_records(self):self.assertEqual(len(self.a['records']),4)
    def test_attestation_not_origin(self):self.assertTrue(all(x['origin']=='UNKNOWN' for x in self.a['features']))
    def test_earliest_material(self):self.assertEqual(self.a['features'][0]['earliest_witness']['id'],'object_D')
    def test_oral_date(self):self.assertIsNone(self.a['records'][2]['composition'])
    def test_parent_not_feature_origin(self):
        r=self.a['features'][2];self.assertEqual(r['documentary_roots_not_feature_origins'],['text_A']);self.assertEqual(r['roots_attesting_feature'],[])
    def test_missing_not_false(self):self.assertIn('text_A',self.a['features'][2]['unknown']);self.assertEqual(self.a['features'][2]['negative'],[])
    def test_explicit_negative(self):
        x=h.load();x['records'][0]['observations']['grid_decoration']=False;r=h.reconstruct(x)['features'][2];self.assertIn('text_A',r['negative']);self.assertNotIn('text_A',r['unknown'])
    def test_invalid_chronology(self):
        x=h.load();x['records'][0]['composition']=[0,1]
        with self.assertRaises(ValueError):h.reconstruct(x)
    def test_unknown_parent(self):
        x=h.load();x['records'][1]['parents']=['not_found']
        with self.assertRaises(ValueError):h.reconstruct(x)
    def test_cycle(self):
        x=h.load();x['records'][0]['parents']=['text_B']
        with self.assertRaises(ValueError):h.reconstruct(x)
    def test_ancestral_assumptions(self):
        counts=[x['count'] for x in self.a['conditional_ancestral_sets']];self.assertEqual(counts[0],1);self.assertEqual(counts[-1],16);self.assertGreater(counts[1],1)
    def test_paleo_candidates(self):self.assertTrue(all(x['candidates']==['grid','horizontal'] for x in self.b['observations']))
    def test_missing_pixels(self):self.assertEqual(sum(v is None for r in self.b['observations'][0]['pixels'] for v in r),30)
    def test_all_missing(self):self.assertEqual(p.candidates([[None]*6 for _ in range(6)]),sorted(p.TEMPLATES))
    def test_full_raster(self):
        for name in p.TEMPLATES:self.assertEqual(p.candidates(p.masked(name,[(x,y) for x in range(6) for y in range(6)])),[name])
    def test_invalid_pixel(self):
        with self.assertRaises(ValueError):p.candidates([[True]*6 for _ in range(6)])
    def test_invalid_mask(self):
        with self.assertRaises(ValueError):p.masked('grid',[(6,0)])
    def test_hypotheses(self):self.assertEqual(len(self.c['hypotheses']),4);self.assertEqual(sum(x['class']=='SAME_PATTERN' for x in self.c['hypotheses']),2)
    def test_source_links(self):self.assertEqual(self.c['source_sha256'],sha(self.b));self.assertEqual(self.d['source_sha256'],sha(self.c));self.assertEqual(self.e['source_sha256'],sha(self.d))
    def test_entropy(self):self.assertAlmostEqual(d.entropy([2,2]),1);self.assertEqual(d.entropy([4,0]),0)
    def test_equal_observation_budget(self):self.assertTrue(all(len(x['points'])==2 for x in self.d['protocols'].values()))
    def test_discrimination(self):self.assertEqual({k:r['gain_bits'] for k,r in self.d['protocols'].items()},{'repeat_A':0.,'two_A':0.,'cross_fragment':1.})
    def test_exhaustive(self):self.assertEqual({k:r['resolved'] for k,r in self.e['protocols'].items()},{'repeat_A':0,'two_A':0,'cross_fragment':4})
    def test_truth_retained(self):self.assertTrue(all(x['truth_retained']==4 for x in self.e['protocols'].values()))
    def test_no_origin_inference(self):self.assertEqual(self.b['historical_link'],'NOT_ESTABLISHED');self.assertFalse(self.e['historical_validation'])
    def test_bad_request(self):
        with self.assertRaises(ValueError):run({'suite':'unknown'})
    def test_replay(self):self.assertEqual(self.result['integrity']['campaign54_replay'],'PASS');self.assertEqual(self.result['integrity']['campaign54_reports'],1)
    def test_idempotence(self):self.assertTrue(self.result['repeat']['reused']);self.assertEqual(self.result['receipt']['head'],self.result['repeat']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            w=HistoricalWorld(Path(tmp)/'db');head=w.init(10);w.run_historical('main',head,P)
            with self.assertRaises(ValueError):w.run_historical('main',head,P)
    def test_no_validation(self):self.assertFalse(self.result['report']['physical_validation']);self.assertFalse(self.result['report']['historical_validation'])
