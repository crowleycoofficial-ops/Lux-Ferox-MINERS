import json,tempfile,unittest,copy
from pathlib import Path
from memoria_scientifica import engine as m
from episteme import engine as e
from revalorisatio import engine as r
from revalorisatio.campaign import run,demo,ReviewWorld,P
from nidus_ferox.engine import sha
class ArchiveReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=demo();cls.i,cls.e,cls.r=cls.d['report']['reports']
    def test_documents(self):self.assertEqual(self.i['metrics']['documents'],40)
    def test_residues(self):self.assertEqual(self.i['metrics']['residue_occurrences'],175)
    def test_unique(self):self.assertEqual(self.i['metrics']['distinct_residue_contents'],115)
    def test_document_integrity(self):
        for x in self.i['documents']:self.assertEqual(sha(m.resolve(x['source'])),x['source']['value_sha256'])
    def test_residue_integrity(self):
        for x in self.i['residue_occurrences']:self.assertEqual(sha(m.resolve(x['source'])),x['content_sha256'])
    def test_reject_unknown_file(self):
        with self.assertRaises(ValueError):m.load('../unknown.json')
    def test_bad_source_hash(self):
        with self.assertRaises(ValueError):m.resolve(dict(self.i['documents'][0]['source'],file_sha256='wrong'))
    def test_bad_value_hash(self):
        with self.assertRaises(ValueError):m.resolve(dict(self.i['documents'][0]['source'],value_sha256='wrong'))
    def test_pointer_escaping(self):self.assertEqual(m.pointer({'a/b':{'~':[42]}},'/a~1b/~0/0'),42)
    def test_pointer_negative(self):
        with self.assertRaises(ValueError):m.pointer([1], '/-1')
    def test_query(self):self.assertEqual(len(m.query(self.i,'spatial_veritas','GRID_INDUCED_LINEAR_INSTABILITY')),1)
    def test_unknown_module(self):
        with self.assertRaises(ValueError):m.query(self.i,'not_present')
    def test_claim_status(self):self.assertEqual([x['status'] for x in self.e['claims']],['SUPPORTED','CONTRADICTED','SUPPORTED','NOT_ESTABLISHED','CONTRADICTED'])
    def test_claim_provenance(self):
        for c in self.e['claims']:
            for ref in c['evidence']:self.assertEqual(sha(m.resolve(ref)),ref['value_sha256'])
    def test_index_link(self):self.assertEqual(self.e['index_sha256'],sha(self.i))
    def test_claim_link(self):self.assertEqual(self.r['episteme_sha256'],sha(self.e))
    def test_bad_link(self):
        with self.assertRaises(ValueError):r.run(self.i,dict(self.e,index_sha256='wrong'))
    def test_spectral_signs(self):self.assertTrue(all(x['sign_match'] for x in self.r['spectral_trials']))
    def test_new_grids(self):self.assertEqual({x['n'] for x in self.r['spectral_trials']},{72,144})
    def test_independent_formula(self):self.assertLess(max(x['independent_formula_error'] for x in self.r['spectral_trials']),1e-12)
    def test_codec_sizes(self):self.assertEqual([x['indexed_bytes'] for x in self.r['codec_trials']],[396,396,72])
    def test_codec_sample_errors(self):self.assertTrue(all(x['sample_error']<=.01 for x in self.r['codec_trials']))
    def test_no_physical_validation(self):self.assertTrue(all(not x['physical_validation'] for x in self.d['report']['reports']))
    def test_replay(self):self.assertEqual(self.d['integrity']['campaign48_replay'],'PASS');self.assertEqual(self.d['integrity']['campaign48_reports'],1)
    def test_idempotence(self):self.assertTrue(self.d['repeat']['reused']);self.assertEqual(self.d['receipt']['head'],self.d['repeat']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=ReviewWorld(Path(d)/'w.db');g=w.init(1);w.run_review('main',g,P)
            with self.assertRaises(ValueError):w.run_review('main',g,P)
    def test_bad_request(self):
        with self.assertRaises(ValueError):run({'suite':'unknown'})
    def test_json(self):self.assertEqual(json.loads(json.dumps(self.d,allow_nan=False)),self.d)
