import unittest,tempfile,copy
from pathlib import Path
from fractions import Fraction as F
from memoria_persistens import engine as m
from isomorphia_formalis import engine as i
from calculus_veritas import engine as v
from calculus_veritas.campaign import ActumWorld,demo,REPORT,REJECT,CERT
from nidus_ferox.engine import sha

class TestActum(unittest.TestCase):
    def test_seed(self):self.assertEqual(m.checkpoint('euler',0)['value'],'1')
    def test_chain(self):
        for method in m.METHODS:
            p=None
            for n in m.CHECKPOINTS:
                a=m.checkpoint(method,n,p);self.assertEqual(v.verify_checkpoint(a,p)['status'],'PASS');p=a
    def test_horizon(self):
        with self.assertRaises(ValueError):m.checkpoint('euler',9)
    def test_wrong_parent(self):
        with self.assertRaises(ValueError):m.checkpoint('rk4',8,m.checkpoint('euler',0))
    def test_missing_parent(self):
        with self.assertRaises(ValueError):m.checkpoint('euler',8)
    def test_wrong_stage_parent(self):
        with self.assertRaises(ValueError):m.checkpoint('euler',16,m.checkpoint('euler',0))
    def test_bad_value_even_rehashed(self):
        a=m.checkpoint('euler',0);b={**a,'value':'2'};self.assertNotEqual(sha(a),sha(b))
        with self.assertRaises(ValueError):v.verify_checkpoint(b)
    def test_bad_dependency(self):
        a=m.checkpoint('euler',0);b=m.checkpoint('euler',8,a);b['dependencies']=['0'*64]
        with self.assertRaises(ValueError):v.verify_checkpoint(b,a)
    def test_bad_status(self):
        a=m.checkpoint('euler',0);a['status']='COMPLETE'
        with self.assertRaises(ValueError):v.verify_checkpoint(a)
    def test_bad_context(self):
        a=m.checkpoint('euler',0);a['h']='1/32'
        with self.assertRaises(ValueError):v.verify_checkpoint(a)
    def test_extra_field(self):
        a=m.checkpoint('euler',0);a['extra']=1
        with self.assertRaises(ValueError):v.verify_checkpoint(a)
    def test_euler(self):self.assertEqual(v.independent('euler',32),F(15,16)**32)
    def test_rk4(self):self.assertEqual(v.independent('rk4',0),1)
    def test_rejection(self):self.assertEqual(m.rejection()['status'],'REJECTED')
    def test_certificate_count(self):self.assertEqual(len(i.run()['certificates']),3)
    def test_negative_controls(self):self.assertTrue(all(not a['eligible'] for a in i.run()['negative_controls']))
    def test_certificates(self):
        for n in i.DOMAINS:self.assertTrue(i.verify_certificate(i.certificate(n)))
    def test_bad_certificate(self):
        a=i.certificate('rc');a['unit']='K'
        with self.assertRaises(ValueError):i.verify_certificate(a)
    def test_negative_certificate(self):
        with self.assertRaises(ValueError):i.certificate('quadratic')

class TestWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=demo()
    def test_persistent_reopen(self):self.assertEqual(self.d['after_reopen']['recurrence_updates'],48)
    def test_seed_updates(self):self.assertEqual(self.d['seed']['recurrence_updates'],16)
    def test_repeat(self):self.assertTrue(self.d['repeat']['reused']);self.assertEqual(self.d['repeat']['recurrence_updates'],0)
    def test_branch_snapshot(self):self.assertEqual(self.d['checkpoint_branch_assets'],5)
    def test_catalogue(self):self.assertEqual(len(self.d['catalogue']),12)
    def test_coordinates(self):self.assertEqual(len(self.d['report']['physical_coordinate_checks']),6)
    def test_receipts(self):self.assertEqual(len(self.d['report']['receipts']),8)
    def test_replay(self):self.assertEqual(self.d['integrity']['actum_replay'],'PASS')
    def test_states(self):self.assertEqual(self.d['integrity']['states'],3)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');g=w.init(2);w.advance('main',g,'seed')
            with self.assertRaises(ValueError):w.advance('main',g,'extend')
    def test_no_seed(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');g=w.init(2)
            with self.assertRaises(ValueError):w.advance('main',g,'extend')
            self.assertEqual(w.head()[0],g)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');g=w.init(1);a=w.advance('main',g,'seed')
            with self.assertRaises(ValueError):w.advance('main',a['head'],'extend')
            self.assertEqual(w.head()[0],a['head'])
    def test_unknown_stage(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');g=w.init(2)
            with self.assertRaises(ValueError):w.advance('main',g,'unknown')
    def test_blob_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');a=w.advance('main',w.init(2),'seed');_,s=w.head();rid=s['entities'][REJECT]
            with w.conn() as c:c.execute('UPDATE objects SET payload=? WHERE id=?',(b'{}',rid))
            with self.assertRaises(ValueError):w.verify_actum()
    def test_semantically_invalid_content_addressed_state(self):
        with tempfile.TemporaryDirectory() as d:
            w=ActumWorld(Path(d)/'db');a=w.advance('main',w.init(3),'seed');_,s=w.head();k=m.slot('euler',8)
            with w.conn() as c:
                v=w.get(c,s['entities'][k]);v['value']='2';s['entities'][k]=w.put(c,v);s['parent']=a['head'];s['tick']+=1;w.commit(c,'main',a['head'],s)
            self.assertEqual(w.verify()['integrity'],'PASS')
            with self.assertRaises(ValueError):w.verify_actum()
