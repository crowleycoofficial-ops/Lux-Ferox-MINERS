import json,tempfile,unittest
from pathlib import Path
import numpy as np
from morphodynamica import engine as m
from morphodynamica.demo import demo

class MorphodynamicaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.rs={t:m.run({'topology':t,'profile':'gradient'}) for t in m.TOPOLOGIES}
    def test_catalog(self): self.assertEqual([len(m.edges(t)) for t in m.TOPOLOGIES],[8,9,12,6])
    def test_invalid(self):
        for p in ({'topology':'external','profile':'gradient'},{'topology':'grid','profile':'custom'},{'topology':'grid','profile':'gradient','steps':2}):
            with self.assertRaises(ValueError): m.run(p)
    def test_laplacian(self):
        for r in self.rs.values():
            L=np.array(r['laplacian']); self.assertTrue(np.array_equal(L,L.T)); self.assertTrue(np.all(L.sum(axis=1)==0))
    def test_spectrum(self):
        for r in self.rs.values(): self.assertAlmostEqual(sum(r['spectrum']),2*r['metrics']['edges'],places=8)
    def test_grid_spectrum(self): self.assertEqual(self.rs['grid']['spectrum'],[0.,1.,1.,2.,3.,3.,4.,4.,6.])
    def test_exact_conservation(self):
        for r in self.rs.values():
            for row in r['history']: self.assertEqual(sum(map(int,row['numerators'])),36*int(row['denominator']))
    def test_maximum_principle(self):
        for r in self.rs.values():
            for row in r['history']: self.assertTrue(all(0<=v<=8 for v in row['excess_temperature_K']))
    def test_variance(self):
        for r in self.rs.values():
            self.assertAlmostEqual(r['history'][0]['variance_K2'],20/3)
            self.assertTrue(all(a['variance_K2']>=b['variance_K2'] for a,b in zip(r['history'],r['history'][1:])))
    def test_uniform(self):
        for t in m.TOPOLOGIES: self.assertTrue(all(x['excess_temperature_K']==[4]*9 for x in m.run({'topology':t,'profile':'uniform'})['history']))
    def test_separate_rows(self):
        r=self.rs['three_rows']; self.assertEqual(r['components'],3)
        for row in r['history']:
            for i,s in enumerate([3,12,21]): self.assertEqual(sum(int(v) for v in row['numerators'][3*i:3*i+3]),s*int(row['denominator']))
    def test_matrix_check(self):
        for r in self.rs.values(): self.assertLess(r['matrix_check_max_error_K'],1e-10)
    def test_first_step(self): self.assertEqual(self.rs['path']['history'][1]['excess_temperature_K'][0],.125)
    def test_no_physical_promotion(self):
        for r in self.rs.values(): self.assertIs(r['physical_validation'],False)
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d); self.assertEqual(r['integrity']['morphodynamica_reports'],8); self.assertEqual(r['integrity']['states'],9); self.assertTrue(r['replay']['reused']); self.assertEqual(r['replay']['cost_units'],0)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=m.MorphodynamicaWorld(Path(d)/'db'); g=w.init(31)
            with self.assertRaises(ValueError): w.run_morphodynamica('main',g,{'topology':'grid','profile':'gradient'})
            self.assertEqual(w.head()[0],g)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=m.MorphodynamicaWorld(Path(d)/'db'); g=w.init(100); p={'topology':'grid','profile':'gradient'}; w.run_morphodynamica('main',g,p)
            with self.assertRaises(ValueError): w.run_morphodynamica('main',g,p)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            w=m.MorphodynamicaWorld(Path(d)/'db'); g=w.init(100); r=w.run_morphodynamica('main',g,{'topology':'grid','profile':'gradient'})
            with w.conn() as c: c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',r['report']))
            with self.assertRaises(ValueError): w.verify_morphodynamica()
    def test_request(self):
        p=json.loads((Path(__file__).resolve().parents[1]/'examples/lot31/request.json').read_text()); self.assertEqual(m.run(p),self.rs['grid'])
