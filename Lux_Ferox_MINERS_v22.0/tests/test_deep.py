import json,tempfile,unittest
from pathlib import Path
from deep_mining.adapters import BASE,url_for,parse,document_url
from deep_mining.engine import Deep

def j(x):return json.dumps(x).encode()
PMC={'resultList':{'result':[{'id':'123','source':'MED','pmcid':'PMC123','title':'Solar thermal','isOpenAccess':'Y','abstractText':'heat exchanger'}]},'nextCursorMark':'abc'}
ATOM=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2401.12345v1</id><title>Solar model</title><summary>Energy</summary></entry></feed>'
FIX={ 'crossref':{'message':{'items':[{'title':['Solar'],'DOI':'10.1234/abc'}]}},'openalex':{'results':[{'display_name':'Solar','id':'https://openalex.org/W1'}]},'zenodo':{'hits':{'hits':[{'id':1,'metadata':{'title':'Solar'}}]}},'hal':{'response':{'docs':[{'title_s':['Solar'],'uri_s':'https://hal.science/hal-1'}]}},'europepmc':PMC,'github':{'items':[{'full_name':'a/b','html_url':'https://github.com/a/b','license':{'spdx_id':'MIT'}}]},'internetarchive':{'response':{'docs':[{'title':'Solar','identifier':'solar'}]}},'softwareheritage':[{'url':'https://github.com/a/b'}],'nasa':{'results':[{'title':'Solar','id':123}]}}
class DeepTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.calls=[]; self.now=0; self.responses=[]
  def transport(u,l,t): self.calls.append(u); return self.responses.pop(0)
  self.e=Deep(self.tmp.name,transport,lambda:self.now,lambda x:setattr(self,'now',self.now+x))
 def tearDown(self): self.e.close(); self.tmp.cleanup()
 def reply(self,b,status=200,headers=None):self.responses.append((status,headers or {},b))
 def test_all_adapters(self):
  for s in BASE:
   with self.subTest(s=s):
    self.assertTrue(url_for(s,'solar',1,2).startswith('https://')); rows,_=parse(s,ATOM if s=='arxiv' else j(FIX[s])); self.assertEqual(len(rows),1);self.assertEqual(rows[0]['route'],'ore')
 def test_bounds(self):
  for args in [('bad','q',1,1),('hal','',1,1),('hal','q',26,1),('hal','q',1,21)]:
   with self.assertRaises(ValueError):url_for(*args)
 def test_offline(self):
  jid=self.e.add('hal','solar'); self.assertEqual(self.e.run(jid)['requests'],0);self.assertEqual(self.calls,[])
 def test_pagination_resume(self):
  jid=self.e.add('europepmc','solar',1,2);self.reply(j(PMC));self.e.run(jid,True);self.now=3;self.reply(j(PMC)); self.e.run(jid,True);self.assertIn('cursorMark=abc',self.calls[1]);self.assertEqual(len(self.e.records()),2); self.assertEqual(self.e.db.execute('SELECT count(*) FROM blobs').fetchone()[0],1)
 def test_parse_failure_retained(self):
  jid=self.e.add('hal','solar');self.reply(b'bad'); r=self.e.run(jid,True)['results'][0];self.assertEqual(r['status'],'error');self.assertTrue((self.e.blobs/r['hash']).exists());self.assertEqual(self.e.db.execute('SELECT next_page FROM campaigns').fetchone()[0],1)
 def test_tailings(self):
  jid=self.e.add('hal','solar');self.reply(j({'response':{'docs':[{}]}})); self.e.run(jid,True);self.assertEqual(len(self.e.records('tailings')),1)
 def test_pmc_document(self):
  jid=self.e.add('europepmc','solar',1,1);self.reply(j(PMC));self.e.run(jid,True);self.now=3;self.reply(b'<article><front><license>CC BY</license></front><body><p>unique calorimeter</p></body></article>');r=self.e.document(1,True);self.assertTrue(r['indexed']);self.assertEqual(r['license'],'CC BY');self.assertEqual(self.e.search('calorimeter')[0]['kind'],'document')
 def test_arxiv_document(self):
  jid=self.e.add('arxiv','all:solar',1,1);self.reply(ATOM);self.e.run(jid,True);self.now=4;self.reply(b'%PDF-1.7\n synthetic');r=self.e.document(1,True);self.assertEqual(r['format'],'pdf');self.assertFalse(r['indexed']);self.assertEqual(r['license'],'UNKNOWN')
 def test_no_arbitrary_document_url(self):
  with self.assertRaises(ValueError):document_url('arxiv_pdf','../../x')
 def test_xml_dtd(self):
  with self.assertRaises(ValueError):parse('arxiv',b'<!DOCTYPE foo [<!ENTITY x "a">]><foo/>')
 def test_rate_limit(self):
  jid=self.e.add('hal','solar');self.reply(b'429',429,{'Retry-After':'120'});self.e.run(jid,True);self.e.run(jid,True);self.assertEqual(len(self.calls),1);self.assertEqual(self.e.db.execute('SELECT due FROM cooldown').fetchone()[0],120)
 def test_integrity(self):
  jid=self.e.add('hal','solar');self.reply(j(FIX['hal']));self.e.run(jid,True);self.assertEqual(self.e.verify(),[]);p=next(self.e.blobs.iterdir());p.write_bytes(b'changed');self.assertEqual(self.e.verify(),[p.name])
 def test_prospects_not_followed(self):
  jid=self.e.add('softwareheritage','solar');self.reply(j([{'url':'https://example.org/a'}]));self.e.run(jid,True);self.assertEqual(len(self.calls),1);self.assertEqual(self.e.db.execute('SELECT host FROM candidates').fetchone()[0],'example.org')
 def test_document_bad_response(self):
  jid=self.e.add('arxiv','all:solar',1,1);self.reply(ATOM);self.e.run(jid,True);self.now=4;self.reply(b'<html>no</html>');self.assertEqual(self.e.document(1,True)['status'],'error');self.assertEqual(self.e.db.execute('SELECT count(*) FROM documents').fetchone()[0],0)
if __name__=='__main__':unittest.main()
