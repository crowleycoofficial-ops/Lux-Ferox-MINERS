import unittest,tempfile,sqlite3
from pathlib import Path
import numpy as np
import registry
from blast_furnace import engine as f
from virtual_labs import engine as ve
from morphogenesis.geometry import FAMILIES,geometry,metrics,mesh,field,obj
from morphogenesis.engine import search,pareto,run,regrade

def g(family='gyroid'):
    return {'family':family,'frequency':2,'seed':12,'hierarchy':.1,'solid_fraction':.35}
class MorphologyTests(unittest.TestCase):
    def test_families(self):
        for family in FAMILIES:
            with self.subTest(family=family): self.assertEqual(geometry(g(family),16).sum(),round(.35*16**3))
    def test_reproducibility(self):
        for family in FAMILIES: self.assertTrue(np.array_equal(geometry(g(family),16),geometry(g(family),16)))
    def test_hierarchy(self):
        a=g(); b=dict(a,hierarchy=0); self.assertFalse(np.array_equal(geometry(a,16),geometry(b,16)))
    def test_bad_grid(self):
        with self.assertRaises(ValueError): geometry(g(),100)
    def test_bad_fraction(self):
        with self.assertRaises(ValueError): geometry(dict(g(),solid_fraction=0),16)
    def test_bad_family(self):
        with self.assertRaises(ValueError): geometry(g('bad'),16)
    def test_metrics(self):
        a=np.zeros((16,16,16),bool); a[:8]=True; m=metrics(a); self.assertEqual(m['porosity'],.5); self.assertEqual(m['solid_largest_fraction'],1); self.assertEqual(m['interface_faces'],256)
    def test_components(self):
        a=np.zeros((16,16,16),bool); a[1,1,1]=a[3,3,3]=True; self.assertEqual(metrics(a)['solid_components'],2); self.assertEqual(metrics(a)['solid_largest_fraction'],.5)
    def test_mesh(self):
        a=np.zeros((16,16,16),bool); a[3:9,3:9,3:9]=True; m=mesh(a); self.assertTrue(m['edge_manifold_closed']); self.assertTrue(len(m['faces'])>0); self.assertTrue(all(0<=c<=1 for v in m['vertices'] for c in v)); self.assertIn('\nf ',obj(m))
    def test_pareto(self):
        a=[{'objectives':[1,1]},{'objectives':[2,2]},{'objectives':[0,3]}]; self.assertEqual(pareto(a),[a[0],a[2]])
    def test_evolution(self):
        r=search(n=16,population=5,generations=3); self.assertEqual(len(r['candidates']),15); self.assertEqual(len(set(x['id'] for x in r['candidates'])),15); self.assertIn(r['selected_id'],r['front_ids']); self.assertTrue(any(x['parents'] for x in r['candidates'])); self.assertTrue(all(b['best_sum']<=a['best_sum'] for a,b in zip(r['history'],r['history'][1:])))
    def test_lineage(self):
        r=search(n=16,population=5,generations=2); by={x['id']:x for x in r['candidates']}; self.assertTrue(all(by[p]['generation']<x['generation'] for x in by.values() for p in x['parents'])); self.assertEqual(r,search(n=16,population=5,generations=2))
    def test_limits(self):
        with self.assertRaises(ValueError): search(population=100)
    def test_persist(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); p=f.persist(root,{'schema':ve.VERSION,'fixture':True}); a=run(p,root/'out',root/'db',n=16,population=5,generations=2); b=run(p,root/'out',root/'db',n=16,population=5,generations=2); self.assertEqual(a['sha256'],b['sha256']); self.assertEqual(b['inserted'],0); self.assertEqual(registry.digest(Path(a['obj']).read_bytes()),f.read(a['snapshot'])['obj_sha256']); self.assertGreater(a['inserted'],10)
    def test_tampering(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); p=f.persist(root,{'schema':ve.VERSION}); p.write_text('{"schema":"virtual.labs.v1","tampered":true}');
            with self.assertRaises(ValueError): run(p,root/'out',root/'db')

    def test_regrade(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); p=f.persist(root,{'schema':ve.VERSION}); a=run(p,root/'out',root/'db',n=16,population=5,generations=1); b=regrade(a['snapshot'],.45); self.assertEqual(b['evaluated'],5); self.assertTrue(b['front_ids']); self.assertEqual(b['source_report'],a['sha256'])
