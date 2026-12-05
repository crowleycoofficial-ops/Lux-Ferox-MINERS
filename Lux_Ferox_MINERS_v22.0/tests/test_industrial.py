import json, tempfile, unittest, threading, os, time
from unittest.mock import patch
from pathlib import Path
from industrial_mining.engine import Industrial, retry_after
from industrial_mining.sources import request_url,decode,group
from industrial_mining.assay import characterize,extract

CROSS=json.dumps({'message':{'items':[{'title':['Heat recovery'],'DOI':'10.1234/abc','URL':'https://doi.org/10.1234/abc'}]}}).encode()
HAL=json.dumps({'response':{'docs':[{'title_s':['Heat'],'uri_s':'https://hal.science/example','docid':1}]}}).encode()
JATS=b'<article><body><p>Thermal recovery</p><table><tr><td>12</td></tr></table><disp-formula id="eq1"><tex-math>q=1</tex-math></disp-formula><fig id="f1"><caption>Graph</caption><graphic href="figure.png"/></fig><supplementary-material href="data.csv"/></body></article>'
class IndustrialTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.now=100000.; self.calls=[]
  def fetch(s,u,l,t): self.calls.append(s); return 200,{},HAL if s=='hal' else CROSS
  self.e=Industrial(self.tmp.name,fetch,lambda:self.now)
 def tearDown(self): self.e.close(); self.tmp.cleanup()
 def test_offline(self):
  self.e.add('crossref','heat'); self.assertEqual(self.e.tick()['requests'],0); self.assertFalse(self.calls)
 def test_parallel(self):
  barrier=threading.Barrier(2)
  def fetch(s,u,l,t): barrier.wait(2); return 200,{},HAL if s=='hal' else CROSS
  self.e.fetch=fetch; self.e.add('crossref','heat'); self.e.add('hal','heat'); result=self.e.tick(True,2)
  self.assertEqual([x['state'] for x in result['results']],['ok','ok'])
 def test_shared_host(self):
  self.e.add('crossref','heat'); self.e.add('nvidia','heat'); self.e.add('siggraph','heat'); self.assertEqual(self.e.tick(True)['requests'],1); self.assertEqual(self.e.tick(True)['requests'],0)
 def test_quota_persists(self):
  self.e.add('crossref','heat',1,3); self.e.tick(True,daily=1); self.e.close(); self.now+=10; self.e=Industrial(self.tmp.name,clock=lambda:self.now); self.assertEqual(self.e.tick(True,daily=1)['requests'],0)
 def test_retry(self):
  self.e.fetch=lambda *a:(429,{'Retry-After':'120'},b'busy'); self.e.add('crossref','heat'); r=self.e.tick(True)['results'][0]; self.assertEqual(r['state'],'error'); self.assertTrue((self.e.blobs/r['hash']).exists()); self.now+=119; self.assertEqual(self.e.tick(True)['requests'],0)
 def test_parse_failure_keeps_blob(self):
  self.e.fetch=lambda *a:(200,{},b'bad'); self.e.add('crossref','heat'); r=self.e.tick(True)['results'][0]; self.assertTrue((self.e.blobs/r['hash']).exists()); self.assertEqual(self.e.db.execute('SELECT page FROM jobs').fetchone()[0],1)
 def test_proxies(self):
  self.assertEqual(group('nvidia'),group('crossref')); self.assertIn('query.affiliation=NVIDIA',request_url('nvidia','heat',5,1)); self.assertIn('query.container-title=SIGGRAPH',request_url('siggraph','heat',5,1)); self.assertEqual(decode('nvidia',CROSS)[0][0]['discovery'],'BIBLIOGRAPHIC_CANDIDATE_CROSSREF')
 def test_epo(self):
  body=b'<world-patent-data><biblio-search><exchange-document country="EP" doc-number="123" kind="A1"><invention-title>Heat</invention-title></exchange-document></biblio-search></world-patent-data>'
  self.assertEqual(decode('epo',body)[0][0]['identifier'],'EP123A1'); self.assertIn('Range=6-10',request_url('epo','ta=heat',5,2))
  with patch.dict(os.environ,{},clear=True):
   self.e.add('epo','ta=heat'); self.assertEqual(self.e.tick(True)['requests'],0)
 def test_xml_assay(self):
  did=self.e.import_bytes('wipo','https://example.org/doc','UNKNOWN','xml',JATS); a=characterize(self.e,did); self.assertEqual(a['route'],'ore'); payload=json.loads((self.e.blobs/a['hash']).read_bytes()); self.assertEqual(payload['tables'][0]['rows'],[['12']]); self.assertEqual(len(payload['equations']),1); self.assertEqual(len(payload['figures']),2); self.assertEqual(characterize(self.e,did)['id'],a['id']); self.assertEqual(self.e.db.execute("SELECT count(*) FROM assay_index WHERE assay_index MATCH 'Thermal'").fetchone()[0],1)
 def test_pdf(self):
  import fitz
  d=fitz.open(); p=d.new_page(); p.insert_text((72,72),'Energy q=1'); b=d.tobytes(); d.close(); did=self.e.import_bytes('local','fixture','UNKNOWN','pdf',b); a=characterize(self.e,did); self.assertEqual(a['route'],'ore'); payload=json.loads((self.e.blobs/a['hash']).read_bytes()); self.assertIn('Energy',payload['text']); self.assertEqual(payload['equations'][0]['page'],1)
 def test_csv(self): self.assertEqual(extract('csv',b'a,b\n1,2')['tables'][0]['rows'][1],['1','2'])
 def test_bad_document(self):
  did=self.e.import_bytes('hackster','fixture','UNKNOWN','pdf',b'not pdf'); a=characterize(self.e,did); self.assertEqual(a['route'],'tailings'); self.assertEqual(a['status'],'FAILED'); self.assertFalse(self.e.verify())
 def test_integrity(self):
  did=self.e.import_bytes('instructables','fixture','UNKNOWN','text',b'abc'); h=self.e.db.execute('SELECT hash FROM documents').fetchone()[0]; (self.e.blobs/h).write_bytes(b'def'); self.assertEqual(self.e.verify(),[h]); self.assertRaises(ValueError,characterize,self.e,did)
 def test_reject_dtd(self): self.assertRaises(ValueError,extract,'xml',b'<!DOCTYPE a><a/>')
 def test_retry_date(self): self.assertEqual(retry_after({'Retry-After':'Thu, 01 Jan 1970 00:02:00 GMT'},0),120)
 def test_deep_bridge(self):
  from deep_mining.engine import Deep
  with tempfile.TemporaryDirectory() as old:
   data=[json.dumps({'resultList':{'result':[{'id':'123','source':'MED','pmcid':'PMC123','title':'Heat','isOpenAccess':'Y'}]},'nextCursorMark':'abc'}).encode(),JATS]; now=[0.]
   d=Deep(old,lambda *a:(200,{},data.pop(0)),lambda:now[0]); j=d.add('europepmc','heat',1,1); d.run(j,True); now[0]=10; self.assertEqual(d.document(1,True)['status'],'ok'); d.close(); did=self.e.import_deep(old,1); self.assertEqual(characterize(self.e,did)['status'],'EXTRACTED_UNVERIFIED')
 def test_budget_bounds(self):
  with self.assertRaises(ValueError): self.e.tick(True,workers=9)
  self.e.add('hal','heat'); self.e.add('crossref','heat'); self.assertEqual(self.e.tick(True,max_requests=1)['requests'],1)
 def test_reserved_attempt_counts(self):
  jid=self.e.add('crossref','heat'); self.e.db.execute("INSERT INTO attempts(job,host,url,at,state) VALUES(?,?,?,?,?)",(jid,group('crossref'),'https://api.crossref.org/works',self.now,'reserved')); self.e.db.commit(); self.assertEqual(self.e.tick(True,daily=1)['requests'],0)
 def test_pdf_table_and_scan_residue(self):
  import fitz
  d=fitz.open(); p=d.new_page()
  for x in (72,172,272): p.draw_line((x,72),(x,132))
  for y in (72,102,132): p.draw_line((72,y),(272,y))
  for x,y,t in [(82,90,'Material'),(182,90,'Mass'),(82,120,'Steel'),(182,120,'12')]: p.insert_text((x,y),t)
  d.new_page(); b=d.tobytes(); d.close(); did=self.e.import_bytes('local','table','UNKNOWN','pdf',b); a=characterize(self.e,did); payload=json.loads((self.e.blobs/a['hash']).read_bytes()); self.assertEqual(a['route'],'mixed'); self.assertTrue(any(t['rows']==[['Material','Mass'],['Steel','12']] for t in payload['tables'])); self.assertIn({'page':2,'reason':'NO_TEXT_OCR_REQUIRED'},payload['residues'])
