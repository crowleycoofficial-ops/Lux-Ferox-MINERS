import json,tempfile,unittest,random,zlib
from pathlib import Path
from informatio.engine import run,compare,entropy,mutual,pack,unpack,InformatioWorld
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot26/request.json').read_text())
class InformatioTests(unittest.TestCase):
    def test_entropy_constant(self): self.assertEqual(entropy([1]*10),0)
    def test_entropy_binary(self): self.assertEqual(entropy([0,1]*4),1)
    def test_entropy_empty(self): self.assertIsNone(entropy([]))
    def test_independent(self): self.assertEqual(mutual([0,0,1,1],[0,1,0,1]),0)
    def test_identical(self): self.assertEqual(mutual([0,1]*4,[0,1]*4),1)
    def test_pair_validation(self):
        for a,b in [([],[]),([1],[1,2])]:
            with self.assertRaises(ValueError): mutual(a,b)
    def test_pack(self): self.assertEqual(unpack(pack([-1,0,1]),3),[-1,0,1])
    def test_bad_payload(self):
        with self.assertRaises(ValueError): unpack(b'abc',1)
    def test_raw(self):
        r=run({**P,'policy':'raw'}); self.assertEqual(r['metrics']['payload_bytes'],720); self.assertEqual(r['reference_mK'],r['received_mK'])
    def test_lossless(self):
        r=run({**P,'policy':'lossless'}); self.assertEqual(r['reference_mK'],r['received_mK']); self.assertEqual(zlib.decompress(bytes.fromhex(r['payload_hex'])),pack(r['reference_mK'])); self.assertLess(r['metrics']['payload_bytes'],720)
    def test_quantization(self):
        r=run(P); self.assertTrue(all(v%250==0 for v in r['received_mK'])); self.assertLessEqual(r['metrics']['max_error_K'],.1255); self.assertLess(r['metrics']['payload_bytes'],720)
    def test_erasure(self):
        r=run({**P,'policy':'erasure'}); self.assertEqual(r['metrics']['received'],142); self.assertEqual(r['residues'][0]['indices'],[i for i,v in enumerate(r['received_mK']) if v is None]); self.assertEqual(r['metrics']['payload_bytes'],180+142*4)
    def test_all_erased(self):
        m=run({**P,'policy':'erasure','erasure_permille':1000})['metrics']; self.assertEqual(m['received'],0); self.assertIsNone(m['mae_K']); self.assertIsNone(m['mutual_information_received_bins_bits']); self.assertAlmostEqual(m['mutual_information_all_bins_bits'],0)
    def test_no_erasure(self):
        r=run({**P,'policy':'erasure','erasure_permille':0}); self.assertEqual(r['received_mK'],r['reference_mK']); self.assertEqual(r['residues'],[])
    def test_duplicate(self):
        m=run(P)['metrics']; self.assertAlmostEqual(m['duplicate_sensor_joint_entropy_bits'],m['entropy_reference_bits']); self.assertAlmostEqual(m['duplicate_sensor_mutual_information_bits'],m['entropy_reference_bits'])
    def test_same_upstream(self): self.assertEqual(len({r['upstream_sha256'] for r in compare(P)['reports'].values()}),1)
    def test_random(self):
        rng=random.Random(26)
        for _ in range(50):
            q=rng.randrange(1,2001); r=run({**P,'quantum_mK':q,'thermal':{**P['thermal'],'steps':60,'shock_start':10,'shock_end':20},'seed':rng.randrange(10000)}); self.assertLessEqual(r['metrics']['max_error_K'],q/2000+.0005000001); self.assertEqual(r['metrics']['coverage'],1)
    def test_invalid(self):
        for q in [{'policy':'bad'},{'quantum_mK':0},{'seed':True},{'erasure_permille':1001},{'extra':0}]:
            with self.assertRaises(ValueError): run({**P,**q})
    def test_reproducibility(self): self.assertEqual(run(P),run(P))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            w=InformatioWorld(Path(t)/'db'); g=w.init(1000); w.fork('other',g); a=w.run_information('main',g,P); b=w.run_information('other',g,{**P,'policy':'raw'}); self.assertNotEqual(a['head'],b['head']); self.assertEqual(w.verify_information()['information_reports'],2); self.assertTrue(w.run_information('main',a['head'],P)['reused'])
    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            w=InformatioWorld(Path(t)/'db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_information('main',g,P)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as t:
            w=InformatioWorld(Path(t)/'db'); g=w.init(1000); w.run_information('main',g,P)
            with self.assertRaises(ValueError): w.run_information('main',g,P)
