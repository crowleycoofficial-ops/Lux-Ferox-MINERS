import tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from PIL import Image
from rupestris_vision import engine as v
from cognitio_historica import engine as c
from palaeosynthesis import engine as s
from palaeosynthesis.campaign import PalaeoWorld,P,demo
from nidus_ferox.engine import sha

class Vision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=v.run()
    def test_accuracy(self):self.assertEqual(self.r['correct'],12)
    def test_known_mask(self):
        self.assertEqual(self.r['segmentation_exact_cases'],0);self.assertGreater(self.r['false_positive_pixels_total'],0);self.assertEqual(self.r['false_negative_pixels_total'],0);self.assertGreater(self.r['minimum_segmentation_iou'],.95)
    def test_negative(self):self.assertIsNone(self.r['negative_control']['candidate'])
    def test_occlusion(self):
        a,vis,t=v.specimen('ring',1,True);d=v.describe(a,vis);self.assertEqual(d['visible_pixels'],1728);self.assertFalse(d['mask'][:,:12].any())
    def test_occluded_color_invariance(self):
        a,vis,t=v.specimen('cross',3,True);b=a.copy();b[:,:12]=0
        self.assertEqual(v.describe(a,vis)['mask_sha256'],v.describe(b,vis)['mask_sha256'])
    def test_rotation(self):
        m=v.template('stripes');vis=np.ones_like(m);self.assertEqual(v.compare(np.rot90(m),vis)['candidate'],'stripes')
    def test_no_forced_choice(self):
        vis=np.zeros((48,48),bool);vis[0,0]=True;m=np.zeros_like(vis);self.assertIsNone(v.compare(m,vis)['candidate'])
    def test_bad_mask(self):
        a,vis,t=v.specimen('ring',0)
        with self.assertRaises(ValueError):v.describe(a,np.zeros_like(vis))
    def test_bad_dtype(self):
        with self.assertRaises(ValueError):v.describe(np.zeros((48,48,3)))
    def test_unknown_motif(self):
        with self.assertRaises(ValueError):v.template('invalid')
    def test_local_png(self):
        a,vis,t=v.specimen('ring',0)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.png';Image.fromarray(a).save(p);r=v.analyze_file(p);self.assertEqual(r['descriptors']['candidate_pixels'],v.describe(a)['candidate_pixels']);self.assertEqual(r['historical_inference'],'NOT_ESTABLISHED')
    def test_local_jpeg(self):
        a,vis,t=v.specimen('ring',0)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.jpg';Image.fromarray(a).save(p);self.assertEqual(v.analyze_file(p)['descriptors']['shape'],[48,48])
    def test_local_oversize(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.png';Image.new('RGB',(2049,1)).save(p)
            with self.assertRaises(ValueError):v.analyze_file(p)
    def test_repeat(self):self.assertEqual(self.r,v.run())
    def test_color_not_chemical(self):
        a=np.full((48,48,3),[180,65,50],np.uint8);self.assertEqual(v.describe(a)['candidate_fraction'],1);self.assertIsNone(v.compare(v.describe(a)['mask'],np.ones((48,48),bool))['candidate'])

class Cognition(unittest.TestCase):
    def test_normalization(self):
        for p in c.P.values():
            for k in (F(0),F(19,100),F(1)):
                self.assertEqual(sum(sum(row) for row in c.joint(p,k)),1)
    def test_marginals(self):
        for p in c.P.values():
            j=c.joint(p,F(19,100));self.assertEqual(tuple(map(sum,j)),p);self.assertEqual(tuple(sum(j[i][k] for i in range(3)) for k in range(3)),p)
    def test_exact_collision(self):self.assertEqual([x['p_same'] for x in c.run()['models']],['1/3','23/50','23/50'])
    def test_nonidentifiability(self):self.assertTrue(c.run()['match_event_nonidentifiable']);self.assertFalse(c.run()['full_joint_equal'])
    def test_full_copy(self):
        j=c.joint(c.P['uniform'],F(1));self.assertTrue(all(j[i][k]==0 for i in range(3) for k in range(3) if i!=k))
    def test_bad_probability(self):
        with self.assertRaises(ValueError):c.joint(c.P['uniform'],F(2))
    def test_biological_nonclaim(self):self.assertEqual(c.run()['biological_claim'],'NOT_ESTABLISHED')

class Synthesis(unittest.TestCase):
    def test_sources(self):
        r=s.run();self.assertEqual(r['vision_sha256'],sha(v.run()));self.assertEqual(r['cognition_sha256'],sha(c.run()))
    def test_scope(self):self.assertFalse(s.run()['historical_validation']);self.assertEqual(s.run()['observations']['real_images_analyzed'],0)
    def test_claims(self):self.assertEqual([x['status'] for x in s.run()['claims']],['SUPPORTED','CONTRADICTED','NOT_ESTABLISHED'])
    def test_replay(self):
        r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['integrity']['campaign57_reports'],1);self.assertEqual(r['integrity']['campaign57_replay'],'PASS')
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=PalaeoWorld(Path(d)/'world.db');g=w.init(10);w.run_palaeo('main',g,P)
            with self.assertRaises(ValueError):w.run_palaeo('main',g,P)
    def test_invalid_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=PalaeoWorld(Path(d)/'world.db');g=w.init(10)
            with self.assertRaises(ValueError):w.run_palaeo('main',g,{'suite':'bad'})
