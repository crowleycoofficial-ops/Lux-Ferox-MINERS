import json, tempfile, unittest, sqlite3
from pathlib import Path
from unittest.mock import patch
from computatio import engine as e
P=json.loads((Path(__file__).resolve().parents[1]/'examples/lot27/request.json').read_text())
class ComputatioTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.cache=e.Cache(Path(self.tmp.name)/'cache.db')
    def test_validate(self): self.assertEqual(len(e.validate(P)['jobs']),24)
    def test_bad_workers(self):
        for n in (0,5,True):
            with self.assertRaises(ValueError): e.validate({**P,'workers':n})
    def test_bad_jobs(self):
        for jobs in ([],P['jobs']*3):
            with self.assertRaises(ValueError): e.validate({**P,'jobs':jobs})
    def test_bad_mode(self):
        with self.assertRaises(ValueError): e.run(P,'unknown')
    def test_cache_required(self):
        with self.assertRaises(ValueError): e.run(P,'cached_threads')
    def test_sequential(self):
        r=e.run(P); self.assertEqual(r['solver_calls'],24); self.assertEqual(r['unique'],8)
    def test_threads(self): self.assertEqual(e.run(P)['result_sha256'],e.run(P,'threads')['result_sha256'])
    def test_cold_cache(self):
        r=e.run(P,'cached_sequential',self.cache); self.assertEqual(r['solver_calls'],8); self.assertEqual(r['batch_duplicates_avoided'],16); self.assertEqual(self.cache.count(),8); self.assertEqual(r['result_sha256'],e.run(P)['result_sha256'])
    def test_cached_threads(self): self.assertEqual(e.run(P,'cached_threads',self.cache)['result_sha256'],e.run(P)['result_sha256'])
    def test_warm_cache(self):
        a=e.run(P,'cached_threads',self.cache)
        with patch.object(e.thermal,'run',side_effect=AssertionError('unexpected solve')):
            b=e.run(P,'cached_sequential',e.Cache(self.cache.path))
        self.assertEqual(b['solver_calls'],0); self.assertEqual(b['persistent_hits_unique'],8); self.assertEqual(a['result_sha256'],b['result_sha256'])
    def test_changed_parameter(self):
        e.run(P,'cached_sequential',self.cache); q={'jobs':[{**P['jobs'][0],'cold_ambient':7}],'workers':1}; self.assertEqual(e.run(q,'cached_sequential',self.cache)['solver_calls'],1)
    def test_fingerprint_invalidation(self):
        p={'jobs':[P['jobs'][0]],'workers':1}; e.run(p,'cached_sequential',self.cache)
        with patch.object(e,'fingerprint',return_value='new-runtime'):
            self.assertEqual(e.run(p,'cached_sequential',self.cache)['solver_calls'],1)
    def test_corruption(self):
        e.run(P,'cached_sequential',self.cache)
        with sqlite3.connect(self.cache.path) as c: c.execute("UPDATE thermal_cache SET digest='bad'")
        with self.assertRaises(ValueError): e.run(P,'cached_sequential',self.cache)
    def test_failed_solver(self):
        with patch.object(e.thermal,'run',return_value={'check_passed':False}):
            with self.assertRaises(ValueError): e.run(P,'cached_sequential',self.cache)
        self.assertEqual(self.cache.count(),0)
    def test_order(self):
        a=e.run(P,'cached_threads',self.cache); b=e.run({**P,'jobs':P['jobs'][::-1]},'cached_threads',self.cache); self.assertEqual(b['result_sha256'],a['result_sha256'][::-1])
    def test_measurements(self):
        r=e.run({'jobs':[P['jobs'][0]],'workers':1}); self.assertGreater(r['measurements']['wall_ns'],0); self.assertGreater(r['measurements']['process_cpu_ns'],0)
if __name__=='__main__': unittest.main()
