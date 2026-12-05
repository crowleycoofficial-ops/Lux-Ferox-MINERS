"""Bounded public search adapters; never follow URLs from content."""
import json,re,xml.etree.ElementTree as ET
from urllib.parse import urlencode,quote
from mining.sources import parse as old_parse
BASE={
 'crossref':('https://api.crossref.org/works',2), 'openalex':('https://api.openalex.org/works',2), 'zenodo':('https://zenodo.org/api/records',3),
 'arxiv':('https://export.arxiv.org/api/query',3), 'hal':('https://api.archives-ouvertes.fr/search/',2), 'europepmc':('https://www.ebi.ac.uk/europepmc/webservices/rest/search',2), 'github':('https://api.github.com/search/repositories',7), 'internetarchive':('https://archive.org/advancedsearch.php',3), 'softwareheritage':('https://archive.softwareheritage.org/api/1/origin/search/',3),
 'nasa':('https://ntrs.nasa.gov/api/pubspace/search',3),
}
DEFERRED={'epo':'https://developers.epo.org/', 'wipo':'https://www.wipo.int/en/web/patentscope/data/index','hackster':'https://www.hackster.io/','instructables':'https://www.instructables.com/','nvidia':'https://research.nvidia.com/publications','siggraph':'https://www.siggraph.org/'}
def url_for(s,q,n,p,cursor=None):
 if s not in BASE or not isinstance(q,str) or not q.strip() or len(q)>500 or not 1<=n<=25 or not 1<=p<=20: raise ValueError('invalid search bounds')
 off=(p-1)*n
 args={'crossref':{'query':q,'rows':n,'offset':off},'openalex':{'search':q,'per_page':n,'page':p},'zenodo':{'q':q,'size':n,'page':p},'arxiv':{'search_query':q,'start':off,'max_results':n},'hal':{'q':q,'rows':n,'start':off,'wt':'json','fl':'docid,title_s,uri_s,doiId_s,abstract_s'},'europepmc':{'query':q,'format':'json','pageSize':n,'cursorMark':cursor or '*','resultType':'core'},'github':{'q':q,'per_page':n,'page':p},'internetarchive':{'q':q,'output':'json','rows':n,'page':p,'fl[]':['identifier','title','description','licenseurl']},'softwareheritage':{'limit':n,'offset':off},'nasa':{'q':q,'page.size':n,'page.from':off}}[s]
 base=BASE[s][0]
 if s=='softwareheritage': base+=quote(q,safe='')+'/'
 return base+'?'+urlencode(args,doseq=True)
def xml(body):
 if b'\x00' in body or re.search(br'<!\s*(DOCTYPE|ENTITY)',body,re.I): raise ValueError('DTD/entity forbidden')
 return ET.fromstring(body)
def string(x):
 if isinstance(x,list): return string(x[0]) if x else ''
 return x if isinstance(x,str) else ''
def record(title,locator,pointer,ident='',license='',abstract='',doc=None):
 title,locator=string(title),string(locator)
 return dict(title=title,locator=locator,pointer=pointer,identifier=string(ident),license=string(license) or 'UNKNOWN',abstract=string(abstract),document=doc,route='ore' if title.strip() and locator.startswith('https://') else 'tailings',status='METADATA_ONLY')
def parse(s,body):
 """Return normalized rows and optional cursor; raw bytes remain authoritative."""
 if s=='arxiv':
  root=xml(body); ns={'a':'http://www.w3.org/2005/Atom'}; rows=[]
  if root.tag!='{http://www.w3.org/2005/Atom}feed': raise ValueError('not Atom feed')
  for i,e in enumerate(root.findall('a:entry',ns)):
   ident=e.findtext('a:id','',ns); title=e.findtext('a:title','',ns); aid=ident.split('/abs/',1)[-1] if '/abs/' in ident else ''
   if '/api/errors' in ident: raise ValueError('arxiv error entry')
   rows.append(record(title,ident.replace('http://arxiv.org/','https://arxiv.org/',1),f'/feed/entry/{i}',aid,abstract=e.findtext('a:summary','',ns),doc={'kind':'arxiv_pdf','id':aid} if aid else None))
  return rows,None
 data=json.loads(body)
 if s in ('crossref','openalex','zenodo'):
  rows=list(old_parse(s,data)); raw={'crossref':lambda:data['message']['items'],'openalex':lambda:data['results'],'zenodo':lambda:data['hits']['hits']}[s]()
  out=[]
  for r,d in zip(rows,raw):
   m=d.get('metadata',{}) if s=='zenodo' else d
   lic=m.get('license'); lic=lic.get('id') if isinstance(lic,dict) else (lic[0].get('URL','') if isinstance(lic,list) and lic and isinstance(lic[0],dict) else lic)
   out.append(record(r['title'],r['locator'],r['pointer'],m.get('doi') or m.get('DOI') or str(d.get('id','')),lic,m.get('abstract') or m.get('description')))
  return out,None
 if s=='hal': raw=data['response']['docs']
 elif s=='europepmc': raw=data['resultList']['result']
 elif s=='github': raw=data['items']
 elif s=='internetarchive': raw=data['response']['docs']
 elif s=='softwareheritage': raw=data
 elif s=='nasa': raw=data['results']
 else: raise ValueError('unknown source')
 if not isinstance(raw,list): raise ValueError('not a list')
 out=[]
 for i,d in enumerate(raw):
  ptr=f'/records/{i}'
  if s=='hal': r=record(d.get('title_s'),d.get('uri_s'),f'/response/docs/{i}',d.get('doiId_s') or str(d.get('docid','')),abstract=d.get('abstract_s'))
  elif s=='europepmc':
   pmc=d.get('pmcid',''); ident=str(d.get('id','')); src=string(d.get('source'))
   loc='https://europepmc.org/article/'+quote(src,safe='')+'/'+quote(ident,safe='') if ident and src else ''
   r=record(d.get('title'),loc,f'/resultList/result/{i}',d.get('doi') or pmc or ident,d.get('license'),d.get('abstractText'),{'kind':'pmc_xml','id':pmc} if pmc and d.get('isOpenAccess')=='Y' else None)
  elif s=='github': r=record(d.get('full_name'),d.get('html_url'),f'/items/{i}',str(d.get('id','')),(d.get('license') or {}).get('spdx_id'),d.get('description'))
  elif s=='internetarchive':
   ident=string(d.get('identifier')); r=record(d.get('title'),'https://archive.org/details/'+quote(ident,safe='') if ident else '',f'/response/docs/{i}',ident,d.get('licenseurl'),d.get('description'))
  elif s=='softwareheritage': r=record(d.get('url'),d.get('url'),f'/{i}',d.get('url'))
  else:
   ident=str(d.get('id','')); r=record(d.get('title'),'https://ntrs.nasa.gov/citations/'+quote(ident,safe='') if ident else '',f'/results/{i}',ident,abstract=d.get('abstract'))
  out.append(r)
 return out,data.get('nextCursorMark') if s=='europepmc' else None

def document_url(kind,ident):
 if kind=='pmc_xml' and re.fullmatch(r'PMC[0-9]{1,12}',ident): return 'https://www.ebi.ac.uk/europepmc/webservices/rest/'+ident+'/fullTextXML'
 if kind=='arxiv_pdf' and re.fullmatch(r'(?:[0-9]{4}\.[0-9]{4,5}|[a-zA-Z.-]+/[0-9]{7})(?:v[0-9]+)?',ident): return 'https://arxiv.org/pdf/'+ident
 raise ValueError('unsupported document locator')
