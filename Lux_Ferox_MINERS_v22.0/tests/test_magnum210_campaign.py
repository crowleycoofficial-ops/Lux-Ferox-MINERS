import unittest,tempfile,json
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
from convergentia_finalis.engine import CATALOG,MagnumWorld,REPORT,replay_all,replay,sha,RESIDUES
from auditio_universalis.engine import audit_manifest

class Magnum210Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.records=replay_all()
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)
 def test_catalog(self):self.assertEqual(list(CATALOG),list(range(172,208)));self.assertEqual(len(set(CATALOG.values())),36)
 def test_replay(self):self.assertEqual(len(self.records),36);self.assertTrue(all(not r['physical_validation'] and not r['actual_approval'] for r in self.records))
 def test_unknown(self):
  for n in (171,208,True,'180'):
   with self.assertRaises(ValueError):replay(n)
 def test_manifest(self):
  p=self.path/'a.txt';p.write_bytes(b'abc');(self.path/'SHA256SUMS.txt').write_text(sha256(b'abc').hexdigest()+'  a.txt\n');self.assertEqual(audit_manifest(self.path)['status'],'PASS');p.write_bytes(b'bad');self.assertEqual(audit_manifest(self.path)['mismatch'],['a.txt']);p.unlink();self.assertEqual(audit_manifest(self.path)['missing'],['a.txt'])
 def test_extra(self):
  (self.path/'SHA256SUMS.txt').write_text('');(self.path/'extra').touch();self.assertEqual(audit_manifest(self.path)['extra'],['extra'])
 def test_bad_path(self):
  for name in ('../escape','/absolute','SHA256SUMS.txt','a/../b'):
   (self.path/'SHA256SUMS.txt').write_text('0'*64+'  '+name+'\n')
   with self.assertRaises(ValueError):audit_manifest(self.path)
 def test_duplicate(self):
  (self.path/'SHA256SUMS.txt').write_text(('0'*64+'  a\n')*2)
  with self.assertRaises(ValueError):audit_manifest(self.path)
 def test_missing_anchor(self):
  w=MagnumWorld(self.path/'world.db');h=w.init(1)
  with patch('convergentia_finalis.engine.replay_all',return_value=self.records):
   with self.assertRaisesRegex(ValueError,'campaign177 required'):w.run_convergentia208('main',h)
  self.assertEqual(w.head()[0],h)
 def test_transaction_isolated(self):
  # Deliberately isolated unit test: substitute anchor validation only.
  # Historical semantic chain verified separately by the integration demo.
  p=self.path/'world.db';w=MagnumWorld(p);h=w.init(1)
  with patch.object(MagnumWorld,'_anchor',return_value='unit-test-anchor'),patch('convergentia_finalis.engine.replay_all',return_value=self.records):
   r=w.run_convergentia208('main',h);self.assertEqual(r['cost_units'],1)
   w=MagnumWorld(p);head,s=w.head();self.assertEqual(len(s['entities']),37);self.assertEqual(len(s['terril']),3)
   again=w.run_convergentia208('main',head);self.assertTrue(again['reused']);self.assertEqual(again['head'],head)
   self.assertEqual(w.verify_convergentia208(False)['benchmarks208'],36)
   with self.assertRaisesRegex(ValueError,'stale head'):w.run_convergentia208('main',h)
 def test_manifest_rehashed_benchmark(self):
  # The expected file comparison must be semantic, not a byte check only.
  with patch('convergentia_finalis.engine.compute',return_value={'forged':True}):
   with self.assertRaisesRegex(ValueError,'benchmark mismatch'):replay(172)
