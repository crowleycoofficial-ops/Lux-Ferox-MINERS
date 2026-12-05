import json,math,tempfile,unittest
from pathlib import Path
from emergentia.engine import P,run,simulate,reference,radial,derivative,rk4,EmergentiaWorld
from emergentia.demo import demo

class EmergentiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=run(P)
        cls.rows={(r['family'],r['mu'],r['omega'],tuple(r['initial'])):r for r in cls.r['experiments']}
    def row(self,m,w=0,x=.25,f='planar'):return self.rows[f,m,w,(x,0.)]
    def test_fixed_suite(self):
        for p in (None,{}, {'suite':'other'}, {**P,'extra':True}):
            with self.assertRaises(ValueError):run(p)
    def test_bad_mu(self):
        for m in (True,2,1.0):
            with self.assertRaises(ValueError):simulate('pitchfork',m,(.25,0.))
    def test_bad_family(self):
        with self.assertRaises(ValueError):simulate('other',1,(.25,0.))
    def test_bad_initial(self):
        with self.assertRaises(ValueError):simulate('pitchfork',1,(2.,0.))
    def test_bad_omega(self):
        with self.assertRaises(ValueError):simulate('pitchfork',1,(.25,0.),1)
    def test_counts(self):
        self.assertEqual(self.r['metrics']['experiments'],16)
        self.assertEqual(self.r['metrics']['transitions'],6400)
        self.assertEqual(self.r['metrics']['reference_checks'],6416)
    def test_reference_error(self):self.assertLess(self.r['metrics']['max_reference_error'],2e-6)
    def test_initial_reference(self):
        for m in (-1,0,1):self.assertEqual(reference((.25,0.),m,1,0),(.25,0.))
    def test_origin(self):
        for r in self.rows.values():
            if r['initial']==[0.,0.]:self.assertTrue(all(x['state']==[0.,0.] for x in r['history']))
    def test_symmetry(self):
        for m in (-1,0,1):
            a=self.row(m,0,.25,'pitchfork');b=self.row(m,0,-.25,'pitchfork')
            for x,y in zip(a['history'],b['history']):self.assertEqual(x['state'][0],-y['state'][0])
    def test_decay(self):self.assertLess(self.row(-1)['metrics']['final_radius'],1e-8)
    def test_critical(self):self.assertAlmostEqual(self.row(0)['metrics']['final_radius'],1/math.sqrt(56),12)
    def test_nonzero_equilibria(self):
        for x in (-1.,1.):self.assertEqual(derivative((x,0.),1,0),(0.,0.))
    def test_growth(self):self.assertAlmostEqual(self.row(1)['metrics']['final_radius'],1.,10)
    def test_cycle_radius(self):self.assertAlmostEqual(self.row(1,1)['metrics']['final_radius'],1.,6)
    def test_rotation(self):self.assertAlmostEqual(self.row(1,1)['metrics']['turns'],20/(2*math.pi),6)
    def test_no_rotation(self):self.assertEqual(self.row(1)['metrics']['turns'],0.)
    def test_radial_reference(self):
        for m in (-1,0,1):
            for t in (0,1,20):self.assertAlmostEqual(math.hypot(*reference((.25,0.),m,1,t)),radial(.25,m,t),14)
    def test_refinement(self):
        def err(h):
            s=(.25,0.)
            for _ in range(round(1/h)):s=rk4(s,1,1,h)
            return math.dist(s,reference((.25,0.),1,1,1))
        self.assertGreater(err(.1)/err(.05),12)
    def test_invariant_residue(self):self.assertEqual(sum(r['kind']=='INVARIANT_ORIGIN' for r in self.r['residues']),2)
    def test_reproducibility(self):self.assertEqual(run(P),json.loads(json.dumps(self.r)))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            r=demo(d);self.assertEqual(r['integrity']['emergentia_reports'],1);self.assertTrue(r['repeat_receipt']['reused']);self.assertEqual(r['receipt']['head'],r['repeat_receipt']['head'])
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=EmergentiaWorld(Path(d)/'w.db');g=w.init(10);w.run_emergentia('main',g,P)
            with self.assertRaises(ValueError):w.run_emergentia('main',g,P)
    def test_request(self):self.assertEqual(json.loads((Path(__file__).resolve().parents[1]/'examples/lot39/request.json').read_text()),P)
