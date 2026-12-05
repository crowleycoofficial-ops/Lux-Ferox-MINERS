import unittest,json
from fractions import Fraction as F
from abductio.engine import geometry,reference,predict,norm,inspect
from praedictio.engine import corpus,run as extension
from praedictio.campaign import run,demo

class Abductio129Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=run();cls.h=cls.r['abductio'];cls.e=cls.r['praedictio'];cls.p=cls.r['parsimonia_explicativa']
 def test_counts(self):self.assertEqual((self.h['count'],self.e['count']),(211,384))
 def test_historical(self):self.assertEqual([self.h['models'][m]['exact'] for m in ('zero','legacy','pooled','pairwise')],[22,211,211,211])
 def test_extension(self):self.assertEqual([self.e['models'][m]['exact'] for m in ('zero','legacy','pooled','pairwise')],[11,64,144,384])
 def test_abstain(self):self.assertEqual(self.e['models']['legacy']['abstain'],320)
 def test_unique(self):self.assertEqual(len({(tuple(c['sizes']),tuple(map(tuple,c['edges']))) for c in corpus()}),384)
 def test_pairwise(self):self.assertTrue(all(r['predictions']['pairwise']['matrix_exact'] for r in self.h['rows']+self.e['rows']))
 def test_two_blocks(self):self.assertTrue(all(r['predictions']['pooled']['matrix_exact'] for r in self.e['rows'] if len(r['sizes'])==2))
 def test_three_blocks(self):self.assertEqual(sum(r['predictions']['pooled']['matrix_exact'] for r in self.e['rows'] if len(r['sizes'])==3),16)
 def test_false_commutation(self):self.assertEqual(self.e['models']['pooled']['commutation_correct'],380)
 def test_norm_witness(self):
  for r in self.e['rows']:
   m=[list(map(F,row)) for row in r['defect']];x=list(map(F,r['norm_witness']));self.assertEqual(max(abs(sum(a*b for a,b in zip(row,x))) for row in m),F(r['norm']))
 def test_cost(self):self.assertEqual([m['input_slots'] for m in self.p['models']],[0,1740,3596,5132])
 def test_internal(self):self.assertEqual(reference([2,2,2],[(0,2)]),reference([2,2,2],[(0,2),(0,1),(4,5)]))
 def test_bad_geometry(self):
  for sizes,edges in [([0,2],[]),([2,2],[(0,0)]),([2,2],[(0,1),(0,1)]),([4,5],[])]:
   with self.assertRaises(ValueError):geometry(sizes,edges)
 def test_json(self):self.assertEqual(self.r,json.loads(json.dumps(self.r)))
 def test_world(self):
  r=demo();self.assertTrue(r['repeat']['reused']);self.assertEqual(r['repeat']['cost_units'],0);self.assertEqual(r['integrity']['abductio129_replay'],'PASS')
