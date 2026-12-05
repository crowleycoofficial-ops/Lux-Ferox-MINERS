import unittest,tempfile
from pathlib import Path
from itertools import combinations
from cognitio_geometrica import engine as geo
from inversio import engine as inv
from representatio import engine as rep
from complementaritas import engine as comp
from complementaritas.campaign import run,InverseWorld,P,demo

class InverseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=run();cls.cat=inv.catalog()
    def test_catalog_size(self):self.assertEqual(len(self.cat),29)
    def test_multiplicities(self):self.assertEqual(sum(self.cat.values()),495)
    def test_orbit_counts(self):
        for p,n in self.cat.items():self.assertEqual(n,len({tuple(sorted((s*x+k)%12 for x in p)) for s in (-1,1) for k in range(12)}))
    def test_empty_observation(self):self.assertEqual(len(inv.invert([None]*7)),29)
    def test_known_zero_lag(self):self.assertEqual(len(inv.invert([4]+[None]*6)),29)
    def test_inconsistent(self):self.assertEqual(inv.invert([4]*7),[])
    def test_invalid_length(self):
        with self.assertRaises(ValueError):inv.invert([4])
    def test_invalid_count(self):
        for x in (True,-1,5,1.0):
            with self.assertRaises(ValueError):inv.invert([x]+[None]*6)
    def test_homometric_pair(self):self.assertEqual(set(inv.invert(geo.autocorrelation(geo.A)[:7])),{geo.A,geo.B})
    def test_nested_stages(self):
        stages=self.r['inversio']['stages'];self.assertEqual([s['classes'] for s in stages],[29,29,12,6,3,3,2,2]);self.assertTrue(all(set(map(tuple,b['candidates']))<=set(map(tuple,a['candidates'])) for a,b in zip(stages,stages[1:])))
    def test_all_true_classes_retained(self):
        groups={}
        for p in self.cat:groups.setdefault(tuple(geo.autocorrelation(p)[:7]),[]).append(p)
        for o,ps in groups.items():self.assertEqual(inv.invert(o),ps)
    def test_gap_sum(self):
        for p in self.cat:self.assertEqual(sum(rep.gaps(p)),12)
    def test_gap_invariance(self):
        for p in combinations(range(12),4):self.assertEqual(rep.gaps(p),rep.gaps(geo.canonical(p)))
    def test_partition_totals(self):
        for n in rep.NAMES:self.assertEqual(sum(map(len,rep.partition((n,)))),29)
    def test_partition_counts(self):self.assertEqual([x['signatures'] for x in self.r['representatio']['rows']],[1,7,15,28,29])
    def test_bad_representation(self):
        with self.assertRaises(ValueError):rep.signature(geo.A,'foo')
    def test_bad_partition(self):
        for p in ((),('max_gap','max_gap'),('foo',)):
            with self.assertRaises(ValueError):rep.partition(p)
    def test_entropy_identity(self):
        for r in self.r['representatio']['rows']+self.r['complementaritas']['rows']:
            for k in ('uniform_classes','uniform_subsets'):self.assertAlmostEqual(r[k]['identity_residual_bits'],0,places=12)
    def test_entropy_priors_differ(self):
        row=self.r['representatio']['rows'][3];self.assertAlmostEqual(row['uniform_classes']['conditional_entropy_bits'],2/29);self.assertAlmostEqual(row['uniform_subsets']['conditional_entropy_bits'],48/495)
    def test_canonical_zero(self):self.assertEqual(self.r['representatio']['rows'][-1]['uniform_classes']['conditional_entropy_bits'],0)
    def test_redundant_observation(self):self.assertEqual(self.r['complementaritas']['rows'][1]['signatures'],28)
    def test_complement(self):self.assertEqual(self.r['complementaritas']['rows'][2]['signatures'],29)
    def test_exact_readings(self):
        rows=self.r['complementaritas']['exact_readings'];self.assertEqual([r['candidates'] for r in rows if r['observed_max_gap'] in (5,6)],[[list(geo.B)],[list(geo.A)]])
    def test_noisy_readings(self):self.assertTrue(all(len(r['candidates'])==2 for r in self.r['complementaritas']['bounded_error_readings']))
    def test_persistence(self):
        d=demo();self.assertEqual(d['report'],self.r);self.assertTrue(d['repeat']['reused']);self.assertEqual(d['integrity']['campaign63_reports'],1)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=InverseWorld(Path(d)/'db');g=w.init(10);w.run_inverse('main',g,P)
            with self.assertRaises(ValueError):w.run_inverse('main',g,P)
    def test_invalid_suite(self):
        with tempfile.TemporaryDirectory() as d:
            w=InverseWorld(Path(d)/'db');g=w.init(10)
            with self.assertRaises(ValueError):w.run_inverse('main',g,{'suite':'other'})
    def test_residues(self):self.assertEqual(len(self.r['residues']),4);self.assertFalse(self.r['historical_validation'])
