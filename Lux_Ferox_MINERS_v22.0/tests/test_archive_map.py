import json,tempfile,unittest
from pathlib import Path
from cartographia import engine as c
from genealogia import engine as g
from lacuna import engine as l
from lacuna.campaign import demo,run,MapWorld,P
from nidus_ferox.engine import sha

class ArchiveMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo=demo(); cls.x,cls.y,cls.z=cls.demo['report']['reports']
    def test_corpus(self):self.assertEqual(len(c.DOCS),43);self.assertEqual(len(c.CORPUS),208)
    def test_frozen_hashes(self):
        for p in c.CORPUS:c.raw(p)
    def test_unknown_file(self):
        with self.assertRaises(ValueError):c.raw('../README.md')
    def test_import_counts(self):self.assertEqual(self.x['metrics']['import_edges'],116);self.assertEqual(self.x['metrics']['import_sites'],160)
    def test_import_provenance(self):
        for edge in self.x['imports']:
            for site in edge['sites']:
                self.assertEqual(site['file_sha256'],c.CORPUS[site['file']]);self.assertGreater(site['line'],0)
    def test_closure(self):self.assertEqual(c.closure(['a','b','c'],[('a','b'),('b','c')]),{'a':['b','c'],'b':['c'],'c':[]})
    def test_closure_cycle(self):self.assertEqual(c.closure(['a','b'],[('a','b'),('b','a')]),{'a':['b'],'b':['a']})
    def test_no_graph_cycle(self):self.assertEqual(self.x['cycles'],[])
    def test_reference_counts(self):self.assertEqual(len(self.x['references']),228);self.assertEqual(self.x['metrics']['distinct_reference_targets'],224)
    def test_resolved(self):
        self.assertEqual(self.x['unresolved'],[])
        for r in self.x['references']:
            self.assertEqual(c.resolve(r['site']),r['target']);c.resolve(r['target'])
    def test_bad_ref(self):
        with self.assertRaises(ValueError):c.resolve(dict(self.x['references'][0]['target'],value_sha256='wrong'))
    def test_lineage_link(self):self.assertEqual(self.y['graph_sha256'],sha(self.x))
    def test_duplicates(self):
        self.assertEqual(self.y['metrics']['residue_occurrences'],177);self.assertEqual(self.y['metrics']['distinct_residues'],117)
        self.assertEqual(sum(len(x['occurrences'])-1 for x in self.y['duplicate_groups']),60)
    def test_duplicate_provenance(self):
        for grp in self.y['duplicate_groups']:
            for r in grp['occurrences']:self.assertEqual(sha(c.resolve(r)),grp['content_sha256'])
    def test_no_independence_inferred(self):
        self.assertEqual(self.y['metrics']['independent_confirmations_established'],0)
        self.assertTrue(all(x['independence']=='NOT_ESTABLISHED' for x in self.y['claims']))
    def test_overlap(self):self.assertEqual(self.y['metrics']['claim_pairs_sharing_exact_targets'],3)
    def test_lacuna_link(self):self.assertEqual(self.z['lineage_sha256'],sha(self.y))
    def test_coverage_counts(self):self.assertEqual(self.z['metrics'],{'cells':30,'linear_archived':15,'nonlinear_archived':6,'missing_cells':9})
    def test_coverage_provenance(self):
        for r in self.z['coverage']:
            for e in r['evidence']:c.resolve(e)
    def test_mode3_archived(self):
        row=next(x for x in self.z['coverage'] if x['grid']==48 and x['mode']==3 and x['kind']=='NONLINEAR_TRAJECTORY')
        self.assertEqual(row['status'],'ARCHIVED');self.assertEqual(row['evidence'][0]['file'],l.A)
    def test_missing_not_false(self):
        self.assertTrue(all(r['status']=='NOT_FOUND_IN_SELECTED_SOURCES' for r in self.z['coverage'] if not r['evidence']))
        self.assertEqual(len(self.z['residues']),10)
    def test_wrong_lineage(self):
        with self.assertRaises(ValueError):l.run(self.x,dict(self.y,graph_sha256='wrong'))
    def test_replay(self):self.assertEqual(self.demo['integrity']['campaign51_replay'],'PASS');self.assertEqual(self.demo['integrity']['campaign51_reports'],1)
    def test_idempotence(self):self.assertEqual(self.demo['receipt']['head'],self.demo['repeat']['head']);self.assertTrue(self.demo['repeat']['reused'])
    def test_bad_request(self):
        with self.assertRaises(ValueError):run({'suite':'not_supported'})
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=MapWorld(Path(d)/'db');h=w.init(1);w.run_map('main',h,P)
            with self.assertRaises(ValueError):w.run_map('main',h,P)
    def test_no_validation(self):self.assertTrue(all(not r['physical_validation'] for r in self.demo['report']['reports']))
