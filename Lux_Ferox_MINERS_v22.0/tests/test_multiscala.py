import json,tempfile,unittest
from fractions import Fraction
from pathlib import Path
from multiscala.engine import run,validate,groups,MultiscalaWorld
from multiscala.demo import demo
from morphodynamica.engine import TOPOLOGIES,PROFILES
from nidus_ferox.engine import sha

class MultiscalaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r={(t,p,s):run({'topology':t,'profile':p,'scale':s}) for t in TOPOLOGIES for p in PROFILES for s in ('cells','triplets','whole')}
    def get(self,t='grid',p='gradient',s='triplets'): return self.r[t,p,s]
    def test_partition(self):
        for s in ('cells','triplets','whole'): self.assertEqual(sorted(sum(groups(s),[])),list(range(9)))
    def test_dof(self):
        self.assertEqual([self.get(s=s)['metrics']['coarse_dof'] for s in ('cells','triplets','whole')],[9,3,1])
    def test_full_identity(self):
        for t in TOPOLOGIES: self.assertEqual(self.get(t,s='cells')['metrics']['max_cell_error_K'],0)
    def test_uniform(self):
        for t in TOPOLOGIES:
            for s in ('cells','triplets','whole'): self.assertEqual(self.get(t,'uniform',s)['metrics']['max_cell_error_K'],0)
    def test_exact_grid_means(self):
        r=self.get(); self.assertTrue(r['exact_group_closure']); self.assertEqual(r['metrics']['max_group_error_K'],0)
    def test_path_nonclosure(self):
        r=self.get('path'); self.assertFalse(r['exact_group_closure']); self.assertGreater(r['metrics']['max_group_error_K'],1)
    def test_ring_nonclosure(self):
        r=self.get('ring'); self.assertFalse(r['exact_group_closure']); self.assertGreater(r['metrics']['max_group_error_K'],0)
    def test_whole_mean(self):
        for t in TOPOLOGIES:
            r=self.get(t,s='whole'); self.assertTrue(r['exact_group_closure']); self.assertEqual(r['metrics']['max_group_error_K'],0)
    def test_whole_disconnected(self): self.assertGreater(self.get('three_rows',s='whole')['metrics']['final_cell_error_K'],3)
    def test_weighted_conservation(self):
        for r in self.r.values():
            for h in r['history']:
                self.assertEqual(sum(c*Fraction(int(x[0]),int(x[1])) for c,x in zip(r['group_capacities_J_K'],h['coarse_temperature_K'])),36)
    def test_operator(self):
        for r in self.r.values():
            for row in r['operator']:
                a=[Fraction(int(x[0]),int(x[1])) for x in row]; self.assertEqual(sum(a),1); self.assertGreaterEqual(min(a),0)
    def test_provenance(self):
        for r in self.r.values(): self.assertEqual(sha(r['source_report']),r['source_sha256']); self.assertFalse(r['physical_validation'])
    def test_detail_loss(self):
        r=self.get(); self.assertEqual(r['metrics']['first_cell_tolerance_failure_step'],0); self.assertEqual(r['metrics']['max_cell_error_K'],1); self.assertLess(r['metrics']['final_cell_error_K'],.1)
        self.assertIn('LOCAL_DETAIL_LOSS',[a['kind'] for a in r['residues']])
    def test_invalid(self):
        for p in ({},{'topology':'grid','profile':'gradient','scale':'other'},{'topology':'x','profile':'gradient','scale':'cells'}):
            with self.assertRaises((ValueError,TypeError)): validate(p)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            w=MultiscalaWorld(Path(d)/'w.db'); g=w.init(100); p={'topology':'grid','profile':'gradient','scale':'triplets'}; a=w.run_multiscala('main',g,p); b=w.run_multiscala('main',a['head'],p)
            self.assertTrue(b['reused']); self.assertEqual(a['report'],b['report']); self.assertEqual(w.verify_multiscala()['multiscala_reports'],1)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=MultiscalaWorld(Path(d)/'w.db'); g=w.init(1)
            with self.assertRaises(ValueError): w.run_multiscala('main',g,{'topology':'grid','profile':'gradient','scale':'triplets'})
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d); self.assertEqual(len(r['variants']),24); self.assertEqual(r['integrity']['multiscala_reports'],24)
    def test_request(self): self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/'examples/lot32/request.json').read_text()),{'topology':'grid','profile':'gradient','scale':'triplets'})
