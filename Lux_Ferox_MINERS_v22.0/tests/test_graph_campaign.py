import unittest,tempfile,copy
from pathlib import Path
from graphus_computationalis import engine as g
from factorizatio import engine as f
from compilatio_scientifica import engine as c
from compilatio_scientifica.campaign import GraphWorld,demo

class GraphTests(unittest.TestCase):
    def test_direct_count(self):self.assertEqual(g.metrics(g.build('direct'))['multiplications'],354)
    def test_shared_count(self):self.assertEqual(g.metrics(g.build('shared'))['multiplications'],82)
    def test_nodes(self):self.assertEqual([g.metrics(g.build(m))['nodes'] for m in g.MODES],[408,88])
    def test_edges(self):self.assertEqual([g.metrics(g.build(m))['edges'] for m in g.MODES],[708,164])
    def test_depth(self):self.assertEqual([g.metrics(g.build(m))['depth'] for m in g.MODES],[33,33])
    def test_determinism(self):self.assertEqual(g.build('shared'),g.build('shared'))
    def test_mode_rejected(self):
        with self.assertRaises(ValueError):g.build('external')
    def test_forward_reference_rejected(self):
        p=g.build('shared');p['nodes'][2]['args']=[2,1]
        with self.assertRaises(ValueError):g.metrics(p)
    def test_invalid_operation(self):
        p=g.build('shared');p['nodes'][0]['op']='other'
        with self.assertRaises(ValueError):g.metrics(p)
    def test_output_equivalence(self):self.assertEqual(c.execute('direct'),c.execute('shared'))
    def test_power(self):self.assertEqual(c.execute('shared'),c.power())
    def test_reference(self):self.assertEqual(c.run()['exact_physical_coordinate_checks'],18)
    def test_reduction(self):self.assertEqual(f.run()['multiplications_avoided'],272)
    def test_units(self):self.assertEqual(len({r['unit'] for r in c.run()['outputs']}),3)
    def test_physical_status(self):self.assertIs(c.run()['physical_validation'],False)
    def test_campaign(self):
        r=demo();self.assertEqual(r['integrity']['graph_replay'],'PASS');self.assertEqual(len(r['report']['actum_dependencies']),18);self.assertTrue(r['repeat']['reused'])
    def test_missing_actum(self):
        with tempfile.TemporaryDirectory() as d:
            w=GraphWorld(Path(d)/'world.db');h=w.init(5)
            with self.assertRaises(ValueError):w.run_graph('main',h)
    def test_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'world.db';w=GraphWorld(p);h=w.init(5);a=w.advance('main',h,'seed');b=w.advance('main',a['head'],'extend');r=w.run_graph('main',b['head']);w=GraphWorld(p);self.assertTrue(w.run_graph('main',r['head'])['reused']);self.assertEqual(w.verify_graph()['graph_reports'],1)
    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            w=GraphWorld(Path(d)/'world.db');h=w.init(5);w.advance('main',h,'seed')
            with self.assertRaises(ValueError):w.run_graph('main',h)
if __name__=='__main__':unittest.main()
