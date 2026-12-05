import json,tempfile,unittest
from pathlib import Path
import numpy as np
from adaptatio import engine as a
from morphometria import engine as m
from morphogenesis_ii import engine as g
from morphogenesis_ii.campaign import demo,CampaignWorld,P
from nidus_ferox.engine import sha

class MotifCampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo=demo();cls.a,cls.m,cls.g=cls.demo['report']['reports']
    def test_spectral_selection(self):self.assertEqual([x['selected_n'] for x in self.a['spectral']],[24,48,96])
    def test_sign(self):
        for x in self.a['spectral']:
            self.assertEqual(x['trials'][-1]['growth']>0,x['continuum_growth']>0)
    def test_spectral_error(self):
        for x in self.a['spectral']:self.assertLessEqual(x['trials'][-1]['error'],.005)
    def test_mode4_rejected(self):self.assertEqual([x['qualified'] for x in self.a['spectral'][2]['trials']],[False,False,True])
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):a.select_grid(5)
    def test_sample_error(self):
        for r in self.a['fields']:
            self.assertLessEqual(max(abs(np.array(r['source']['final'][0])-r['compression']['reconstructed'])),a.TOL)
    def test_periodic(self):
        for r in self.a['fields']:
            c=r['compression'];self.assertEqual(c['indices'][0],0);self.assertEqual(c['indices'][-1],48);self.assertEqual(c['values'][0],c['values'][-1])
    def test_constant(self):self.assertEqual(a.compress(np.ones(48))['unique_points'],4)
    def test_bad_samples(self):
        for bad in ([1],np.full(48,np.nan)):
            with self.assertRaises(ValueError):a.compress(bad)
    def test_original_provenance(self):
        for r in self.a['fields']:self.assertEqual(sha(r['source']),r['source_sha256'])
    def test_descriptor_modes(self):self.assertEqual([x['source']['dominant_mode'] for x in self.m['fields']],[2,3,4])
    def test_reconstruction_modes(self):self.assertTrue(all(x['same_dominant_mode'] for x in self.m['fields']))
    def test_translation(self):
        for x in self.m['fields']:
            for k in ('rms','dominant_power_fraction','positive_fraction'):self.assertAlmostEqual(x['source'][k],x['shifted'][k],places=12)
    def test_uniform_descriptor(self):self.assertIsNone(m.describe(np.ones(48))['dominant_mode'])
    def test_power_bounds(self):
        for x in self.m['fields']:self.assertTrue(0<=x['source']['dominant_power_fraction']<=1)
    def test_geometry_closed_period(self):
        for x in self.g['visuals']:self.assertEqual(x['points'][0][1],x['points'][-1][1])
    def test_geometry_scale(self):
        for x,y in zip(self.g['visuals'],self.a['fields']):self.assertAlmostEqual(x['points'][0][1],y['source']['final'][0][0],places=8)
    def test_mode4_not_certified(self):self.assertFalse(self.g['visuals'][2]['continuum_linear_instability'])
    def test_historical_scope(self):self.assertEqual(self.g['historical_reference']['relation'],'comparison_only')
    def test_provenance(self):self.assertEqual(self.m['upstream_sha256'],sha(self.a));self.assertEqual(self.g['upstream_sha256'],sha(self.m))
    def test_bad_provenance(self):
        with self.assertRaises(ValueError):g.run(self.a,dict(self.m,upstream_sha256='wrong'))
    def test_replay(self):self.assertEqual(self.demo['integrity']['campaign45_replay'],'PASS');self.assertEqual(self.demo['integrity']['campaign45_reports'],1)
    def test_idempotence(self):self.assertTrue(self.demo['repeat']['reused']);self.assertEqual(self.demo['receipt']['head'],self.demo['repeat']['head'])
    def test_json(self):self.assertEqual(json.loads(json.dumps(self.demo,allow_nan=False)),self.demo)
    def test_no_physical_validation(self):self.assertTrue(all(not r['physical_validation'] for r in (self.a,self.m,self.g)))
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=CampaignWorld(Path(d)/'world.db');head=w.init(1)
            with self.assertRaises(ValueError):w.run_campaign('main',head,{'suite':'bad'})
