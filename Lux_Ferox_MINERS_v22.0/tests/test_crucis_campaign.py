import unittest
from fractions import Fraction as F
from collections import Counter
from recuperatio_scientifica import engine as rec
from theoremata import engine as th
from experimentum_crucis import engine as exp
from experimentum_crucis.campaign import demo
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from certitudo_numerica import engine as c

class TestCrucis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=rec.run();cls.t=th.run();cls.e=exp.run()
    def test_recovery_count(self):self.assertEqual(len(self.r['cases']),28)
    def test_recovery_all(self):self.assertEqual(self.r['reproduced'],28)
    def test_distinct(self):self.assertEqual(self.r['distinct_cases'],14)
    def test_deferred(self):self.assertEqual(len(self.r['deferred']),8)
    def test_provenance(self):
        from nidus_ferox.engine import sha
        reports=rec.archived()
        for row in self.r['cases']:
            self.assertEqual(row['report_sha256'],sha(reports[row['lot']]))
            section=dict(rec.SOURCES)[row['lot']]
            self.assertIn(row['residue_sha256'],[sha(x) for x in reports[row['lot']][section]['residues']])
    def test_identity(self):self.assertTrue(all(x['verified'] for x in self.t['identities']))
    def test_residuals(self):self.assertTrue(all(x['verified'] for x in self.t['residuals']))
    def test_invalid_identity(self):
        with self.assertRaises(ValueError):th.identity(3)
    def test_no_formal_claim(self):self.assertFalse(self.t['formal_kernel_proof'])
    def test_new(self):self.assertFalse(set(exp.NEW)&set(c.CATALOG));self.assertEqual(sum(r['partition']=='new' for r in self.e['cases']),6)
    def test_hypotheses(self):self.assertEqual([x['status'] for x in self.e['hypotheses']],['REFUTED','REFUTED','MATCHED_ON_CORPUS'])
    def test_h1(self):self.assertEqual(len(self.e['hypotheses'][0]['witnesses']),2)
    def test_h2(self):self.assertEqual(len(self.e['hypotheses'][1]['witnesses']),1)
    def test_qualified(self):self.assertEqual(self.e['qualified'],36)
    def test_steps(self):self.assertEqual(Counter(x['steps'] for x in self.e['cases']),{2:11,4:8,8:17})
    def test_operations(self):self.assertEqual((self.e['applications'],self.e['reference_applications']),(190,288))
    def test_bounds(self):
        for row in self.e['cases']:self.assertLessEqual(F(row['hybrid_error_exact']),F(row['bound_exact']));self.assertLessEqual(F(row['bound_exact']),c.TOL)
    def test_invariants(self):self.assertTrue(all(x['hybrid_invariants'] for x in self.e['cases']))
    def test_same(self):self.assertTrue(all(x['prior_same'] for x in self.e['cases'] if x['partition']=='historical'))
    def test_unqualified_degree(self):
        n,e=exp.geometry('grid');v=g.initial(n,'uniform')
        self.assertEqual(exp.cheap('grid','uniform')[1],4)
        with self.assertRaises(ValueError):c.solve(2,v,e)
    def test_demo(self):
        d=demo();self.assertEqual(d['integrity']['crucis_replay'],'PASS');self.assertTrue(d['repeat']['reused']);self.assertEqual(len(d['report']['prior_reports']),3)
    def test_no_physical(self):self.assertFalse(self.e['physical_validation'])
