import io,json,stat,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from autonomous_mining.engine import Autonomous,routes
from autonomous_mining.feeds import members,sync_sftp
from industrial_mining.assay import characterize

class Lot06(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.t=100000; self.a=Autonomous(self.root/'store',clock=lambda:self.t)
 def tearDown(self): self.a.close(); self.tmp.cleanup()
 def archive(self):
  f=io.BytesIO()
  with zipfile.ZipFile(f,'w') as z:
   z.writestr('../patent.xml','<patent><title>Solar thermal device</title><p>Unexpected limitation in heat recovery.</p></patent>'); z.writestr('other.bin',b'abc')
  return f.getvalue()
 def test_archive_preserved(self):
  b=self.archive(); fid=self.a.ingest('wipo','inbox:wipo/lot.zip','UNKNOWN',b)
  self.assertEqual(self.a.ingest('wipo','inbox:wipo/lot.zip','UNKNOWN',b),fid)
  self.assertEqual(self.a.stats()['auto_members'],2); self.assertEqual(self.a.stats()['documents'],1); self.assertFalse((self.root/'patent.xml').exists()); self.assertEqual(self.a.e.verify(),[])
 def test_invalid_archive_retained(self):
  self.a.ingest('wipo','bad.zip','UNKNOWN',b'broken'); self.assertEqual(self.a.stats()['auto_members'],1); self.assertEqual(self.a.stats()['documents'],0); self.assertEqual(self.a.e.verify(),[])
 def test_inbox_replay(self):
  d=self.root/'inbox'; d.mkdir(); (d/'a.zip').write_bytes(self.archive()); (d/'.partial').write_bytes(b'x')
  self.assertEqual(len(self.a.inbox('wipo',d)),1); self.assertEqual(self.a.inbox('wipo',d),[])
 def test_periodic_bucket(self):
  c=[{'source':'crossref','query':'heat','period_seconds':3600}]; self.assertEqual(self.a.schedule(c),1); self.assertEqual(self.a.schedule(c),0); self.t+=3600; self.assertEqual(self.a.schedule(c),1)
 def test_dispatch_idempotent(self):
  self.a.ingest('wipo','a.xml','UNKNOWN',b'<x>thermal energy https://example.org/ref</x>'); d=self.a.db.execute('SELECT id FROM documents').fetchone()[0]; characterize(self.a.e,d)
  self.assertGreater(self.a.dispatch(),0); self.assertEqual(self.a.dispatch(),0); self.assertGreater(self.a.stats()['auto_prospects'],0); self.assertIn('patent',routes('wipo','thermal energy'))
 def test_recovery_utf16(self):
  d=self.a.e.import_bytes('local','local:utf16','UNKNOWN','text','Heat recovery'.encode('utf-16')); characterize(self.a.e,d)
  self.assertEqual(self.a.recover(),1); self.assertEqual(self.a.recover(),0); r=json.loads(self.a.db.execute('SELECT payload FROM auto_recovery').fetchone()[0]); self.assertEqual(r['state'],'CANDIDATES_RECOVERED'); self.assertEqual(r['candidates'][0]['value'],'Heat recovery'); self.assertGreater(self.a.reinject(),0); self.assertEqual(self.a.reinject(),0)
 def test_byproducts(self):
  d=self.a.e.import_bytes('local','local:test','UNKNOWN','text',b'An unexpected result was observed.'); characterize(self.a.e,d); self.assertEqual(self.a.byproducts(),1); self.assertEqual(self.a.byproducts(),0); self.assertTrue(json.loads(self.a.db.execute('SELECT payload FROM auto_byproducts').fetchone()[0])['hits'])
 def test_tick_restart(self):
  d=self.root/'inbox'; d.mkdir(); (d/'lot.zip').write_bytes(self.archive()); cfg={'inboxes':[{'source':'wipo','path':str(d)}]}
  r=self.a.tick(cfg); self.assertEqual(r['imports'],1); self.assertEqual(r['assays'],1); self.assertEqual(r['network']['requests'],0)
  self.a.close(); self.a=Autonomous(self.root/'store',clock=lambda:self.t); r=self.a.tick(cfg); self.assertEqual(r['imports'],0); self.assertEqual(r['assays'],0); self.assertEqual(self.a.stats()['auto_cycles'],2)
 def test_google_resume(self):
  c={'google_wo':[{'project':'test','term':'heat','start':20200101,'end':20201231,'max_bytes':1000,'limit':1}]}
  with patch('autonomous_mining.feeds.google_wo',side_effect=[(b'publication_number\nWO-1-A1\n','WO-1-A1',1),(b'publication_number\n','WO-1-A1',0)]) as g:
   self.a.tick(c,online=True); self.a.tick(c,online=True); self.a.tick(c,online=True); self.assertEqual(g.call_count,2); self.assertEqual(g.call_args_list[1].args[4],'WO-1-A1')
 def test_no_remote_offline(self):
  with patch('autonomous_mining.feeds.sync_sftp') as s, patch('autonomous_mining.feeds.google_wo') as g:
   self.a.tick({'sftp':[{}],'google_wo':[{}]}); s.assert_not_called(); g.assert_not_called()
 def test_sftp_atomic(self):
  body=b'<x>data</x>'; a=SimpleNamespace(filename='week.xml',st_mode=stat.S_IFREG,st_size=len(body),st_mtime=1)
  class S:
   def __enter__(self): return self
   def __exit__(self,*args): pass
   def get_channel(self): return self
   def settimeout(self,t): pass
   def listdir_attr(self,r): return [a]
   def open(self,*args): return io.BytesIO(body)
   def stat(self,r): return a
  class C:
   def connect(self,*args,**kw): pass
   def open_sftp(self): return S()
   def close(self): pass
  d=self.root/'inbox'; args=(d,'host','user','/weekly','known')
  self.assertEqual(sync_sftp(*args,client_factory=C),['week.xml']); self.assertEqual(sync_sftp(*args,client_factory=C),[]); self.assertEqual((d/'week.xml').read_bytes(),body)
 def test_ocr(self):
  import fitz,shutil
  if not shutil.which('tesseract'): self.skipTest('tesseract unavailable')
  # Synthetic bitmap: no embedded text layer.
  from PIL import Image,ImageDraw,ImageFont
  img=Image.new('RGB',(800,250),'white'); draw=ImageDraw.Draw(img); font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',45); draw.text((40,60),'HEAT RECOVERY',font=font,fill='black'); f=io.BytesIO(); img.save(f,format='PNG'); doc=fitz.open(); p=doc.new_page(width=800,height=250); p.insert_image(p.rect,stream=f.getvalue()); b=doc.tobytes(); doc.close()
  d=self.a.e.import_bytes('local','local:scan','UNKNOWN','pdf',b); characterize(self.a.e,d); self.a.recover(ocr=True); r=json.loads(self.a.db.execute('SELECT payload FROM auto_recovery').fetchone()[0]); self.assertTrue(any('HEAT' in x['text'].upper() for x in r['ocr']),r)
if __name__=='__main__': unittest.main()
