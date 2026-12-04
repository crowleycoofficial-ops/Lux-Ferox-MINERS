import unittest,tempfile
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from observabilitas import engine as o
from identificatio import engine as i
from sensorium import engine as s
from quorum_scientificum import engine as q
from polyscopia import engine as p
from quorum_veritas import engine as v
from quorum_veritas.campaign import run,QuorumWorld,P,demo

class QuorumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=run()
    def test_catalog(self):self.assertEqual(len(set(o.STATES)),162)
    def test_passive_balance(self):
        for a,b,g in o.STATES:self.assertEqual(o.observe((a,b,g),'a1')+o.observe((a,b,g),'b1'),a+b)
    def test_maximum_principle(self):
        for a,b,g in o.STATES:
            for n in ('a1','b1'):self.assertTrue(min(a,b)<=o.observe((a,b,g),n)<=max(a,b))
    def test_rank_zero(self):self.assertEqual(o.rank([]),0)
    def test_rank_duplicate(self):self.assertEqual(o.rank([o.row(n,o.G[0]) for n in ('total','total_copy')]),1)
    def test_rank_time(self):
        for g in o.G:self.assertEqual(o.rank([o.row(n,g) for n in ('a0','a1')]),2)
    def test_full_catalog(self):self.assertEqual(i.invert([]),o.STATES)
    def test_duplicate_equations(self):self.assertEqual(i.invert(i.readings(o.TRUTH,('total',))),i.invert(i.readings(o.TRUTH,('total','total_copy'))))
    def test_identification(self):self.assertEqual(i.invert(i.readings(o.TRUTH,('total','a0','a1'))),(o.TRUTH,))
    def test_uniform(self):self.assertEqual(len(i.invert(i.readings(o.UNIFORM,o.NAMES))),2)
    def test_all_states_retained(self):
        for x in o.STATES:self.assertIn(x,i.invert(i.readings(x,o.NAMES)))
    def test_inconsistent(self):self.assertEqual(i.invert([('total',F(20),F(0))]),())
    def test_invalid_name(self):
        with self.assertRaises(ValueError):i.invert([('none',F(1),F(0))])
    def test_negative_error(self):
        with self.assertRaises(ValueError):i.invert([('total',F(1),F(-1))])
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):i.invert([('total',F(1),F(0))]*2)
    def test_bounds_monotone(self):
        rows=self.r['sensorium']['uniform_absolute_bounds'];cs=[x['count'] for x in rows.values()];self.assertEqual(cs,sorted(cs));self.assertEqual(cs,[1,1,2,2,17])
    def test_bounds_retain(self):self.assertTrue(all(x['truth_retained'] for x in self.r['sensorium']['uniform_absolute_bounds'].values()))
    def test_quorum_subsets(self):self.assertEqual(self.r['quorum_scientificum']['subsets_per_profile'],256)
    def test_quorum_minimal(self):
        rows=self.r['quorum_scientificum']['profiles']['gradient']['minimal_sufficient_subsets'];self.assertEqual(len(rows),10)
        for ns in rows:
            self.assertEqual(len(i.invert(i.readings(o.TRUTH,ns))),1)
            for n in ns:self.assertGreater(len(i.invert(i.readings(o.TRUTH,[x for x in ns if x!=n]))),1)
    def test_quorum_uniform(self):self.assertIsNone(self.r['quorum_scientificum']['profiles']['uniform']['minimum_count'])
    def test_quorum_redundant(self):self.assertEqual(self.r['quorum_scientificum']['profiles']['gradient']['examples'][0]['count'],2)
    def test_geometry(self):self.assertEqual(len(self.r['polyscopia']['geometry']['autocorrelation_candidates']),2);self.assertEqual(len(self.r['polyscopia']['geometry']['complement_candidates']),1)
    def test_honest(self):self.assertTrue(self.r['quorum_veritas']['honest']['truth_retained'])
    def test_biased_conflict(self):self.assertEqual(self.r['quorum_veritas']['biased_full']['status'],'INCONSISTENT')
    def test_leave_group(self):
        rows=self.r['quorum_veritas']['leave_lineage_out'];self.assertTrue(rows['thermometer_a']['truth_retained']);self.assertFalse(rows['thermometer_b']['truth_retained']);self.assertEqual(rows['thermometer_b']['count'],1)
    def test_wrong_unique(self):self.assertEqual(self.r['quorum_veritas']['coherent_bias']['count'],1);self.assertFalse(self.r['quorum_veritas']['coherent_bias']['truth_retained'])
    def test_missing(self):self.assertEqual(self.r['quorum_veritas']['missing_temporal']['count'],2)
    def test_persistence(self):
        d=demo();self.assertEqual(d['report'],self.r);self.assertTrue(d['repeat']['reused']);self.assertEqual(d['integrity']['campaign69_reports'],1)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=QuorumWorld(Path(d)/'db');g=w.init(10);w.run_quorum('main',g,P)
            with self.assertRaises(ValueError):w.run_quorum('main',g,P)
    def test_invalid_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=QuorumWorld(Path(d)/'db');g=w.init(10)
            with self.assertRaises(ValueError):w.run_quorum('main',g,{'suite':'bad'})
    def test_residues(self):self.assertEqual(len(self.r['residues']),8);self.assertFalse(self.r['physical_validation'])
