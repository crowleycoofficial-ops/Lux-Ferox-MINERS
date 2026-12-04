import unittest,tempfile
from pathlib import Path
from fractions import Fraction as F
from isomorphia.engine import run as iso,mapping,DOMAINS,NEG
from memoria_computationalis.engine import Memory,key,factor,run as mem,HS,STEPS,METHODS,MODES
from calculus_communis.engine import run as calc,batch,requests,physical_reference
from calculus_communis.campaign import CalculusWorld,demo,P,run

class TestIsomorphia(unittest.TestCase):
    def test_domain_count(self):self.assertEqual(len(iso()['mappings']),3)
    def test_same_signature(self):self.assertEqual(len({mapping(x)['signature'] for x in DOMAINS}),1)
    def test_units(self):self.assertEqual([mapping(x)['unit'] for x in DOMAINS],['K','V','1'])
    def test_scales(self):self.assertEqual([mapping(x)['time_scale_s'] for x in DOMAINS],[1500,10,60])
    def test_negative(self):self.assertTrue(all(not x['eligible'] for x in iso()['negative_controls']))
    def test_reject(self):
        for n in NEG:
            with self.assertRaises(ValueError):mapping(n)

class TestMemory(unittest.TestCase):
    def test_euler(self):self.assertEqual(factor('euler',F(1,16)),F(15,16))
    def test_rk4(self):self.assertEqual(factor('rk4',F(1,16)),sum((-F(1,16))**i/F([1,1,2,6,24][i]) for i in range(5)))
    def test_key_method(self):self.assertNotEqual(key('euler',HS[0]),key('rk4',HS[0]))
    def test_key_step(self):self.assertNotEqual(key('euler',HS[0]),key('euler',HS[1]))
    def test_invalid_key(self):
        with self.assertRaises(ValueError):key('euler',HS[0],'bad')
    def test_invalid_horizon(self):
        with self.assertRaises(ValueError):Memory('prefix').get(key('euler',HS[0]),100)
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):Memory('bad')
    def test_values(self):
        for mode in MODES:
            for method in METHODS:
                for h in HS:
                    m=Memory(mode)
                    for n in STEPS:self.assertEqual(m.get(key(method,h),n),factor(method,h)**n)
    def test_prefix_order(self):
        m=Memory('prefix');k=key('euler',HS[0]);m.get(k,32);m.get(k,8);self.assertEqual(m.transitions,32);self.assertEqual(m.hits,1)
    def test_endpoint_count(self):self.assertEqual(mem()['examples'][1]['recurrence_updates'],56)
    def test_prefix_count(self):self.assertEqual(mem()['examples'][2]['recurrence_updates'],32)
    def test_none_count(self):self.assertEqual(mem()['examples'][0]['recurrence_updates'],112)

class TestCommon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=calc()
    def test_count(self):self.assertEqual(len(requests()),54)
    def test_outputs(self):self.assertEqual(len({r['output_sha256'] for r in self.r['comparisons']}),1)
    def test_updates(self):self.assertEqual([r['recurrence_updates'] for r in self.r['comparisons']],[1008,336,192])
    def test_storage(self):self.assertEqual([r['stored_values'] for r in self.r['comparisons']],[0,18,198])
    def test_checks(self):self.assertTrue(all(r['exact_checks']==54 for r in self.r['comparisons']))
    def test_physical(self):
        for _,k,n,s,t,_ in requests():self.assertEqual(physical_reference(k[2],k[3],n,s,t),s*factor(k[2],k[3])**n)
    def test_times(self):
        out,_=batch('prefix',requests());self.assertEqual([x[4] for x in out[:3]],[750,5,30])
    def test_continuous_error(self):self.assertGreater(self.r['normalized_error_vs_continuous']['euler'],self.r['normalized_error_vs_continuous']['rk4'])
    def test_timing_excluded(self):self.assertNotIn('timing',self.r)
    def test_replay(self):
        d=demo();self.assertEqual(d['integrity']['campaign81_reports'],1);self.assertTrue(d['repeat']['reused']);self.assertEqual(d['report'],run())
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=CalculusWorld(Path(d)/'db');g=w.init(2);w.run_calculus('main',g,P)
            with self.assertRaises(ValueError):w.run_calculus('main',g,P)
    def test_bad_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=CalculusWorld(Path(d)/'db');g=w.init(2)
            with self.assertRaises(ValueError):w.run_calculus('main',g,{})
