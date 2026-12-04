"""Lot 04: persistent bounded campaigns and full-document acquisition."""
import json,sqlite3,time,hashlib,os,tempfile,re,contextlib,fcntl
from pathlib import Path
from urllib.request import build_opener,Request,ProxyHandler
from urllib.error import HTTPError
from mining.engine import NoRedirect,canon,sha
from .adapters import BASE,DEFERRED,url_for,parse,document_url,xml
MAX_META=4*1024*1024; MAX_DOC=24*1024*1024

def fetch(url,limit,timeout):
 req=Request(url,headers={'User-Agent':'LuxFerox-Miners/1.3','Accept-Encoding':'identity','Accept':'*/*'})
 try:
  with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=timeout) as r:
   if r.headers.get('Content-Encoding','identity').lower()!='identity': raise ValueError('unsupported encoding')
   b=r.read(limit+1)
   if len(b)>limit: raise ValueError('response exceeds limit')
   return r.status,dict(r.headers.items()),b
 except HTTPError as e:
  with e: return e.code,dict(e.headers.items()),e.read(limit+1)[:limit]

class Deep:
 def __init__(self,root,transport=fetch,clock=time.time,sleep=time.sleep):
  self.root=Path(root); self.root.mkdir(parents=True,exist_ok=True); self.blobs=self.root/'blobs'; self.blobs.mkdir(exist_ok=True)
  self.db=sqlite3.connect(self.root/'deep.sqlite3'); self.db.row_factory=sqlite3.Row; self.db.execute('PRAGMA foreign_keys=ON'); self.db.execute('PRAGMA journal_mode=WAL')
  self.transport=transport; self.clock=clock; self.sleep=sleep
  self.db.executescript('''CREATE TABLE IF NOT EXISTS campaigns(id TEXT PRIMARY KEY,source TEXT,q TEXT,n INTEGER,pages INTEGER,next_page INTEGER DEFAULT 1,cursor TEXT,state TEXT DEFAULT 'ready');
  CREATE TABLE IF NOT EXISTS blobs(hash TEXT PRIMARY KEY,size INTEGER);
  CREATE TABLE IF NOT EXISTS acquisitions(id INTEGER PRIMARY KEY,campaign TEXT,page INTEGER,url TEXT,status INTEGER,hash TEXT REFERENCES blobs(hash),at REAL,detail TEXT,ms INTEGER);
  CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,campaign TEXT,page INTEGER,hash TEXT REFERENCES blobs(hash),pointer TEXT,payload TEXT,route TEXT,UNIQUE(campaign,page,pointer));
  CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY,record INTEGER REFERENCES records(id),hash TEXT REFERENCES blobs(hash),url TEXT,license TEXT,format TEXT,UNIQUE(record,hash));
  CREATE TABLE IF NOT EXISTS candidates(host TEXT PRIMARY KEY,example TEXT,source TEXT,state TEXT DEFAULT 'review');
  CREATE TABLE IF NOT EXISTS cooldown(source TEXT PRIMARY KEY,due REAL);
  CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(kind UNINDEXED,ref UNINDEXED,title,body);''')
 def close(self): self.db.close()
 @contextlib.contextmanager
 def lock(self):
  with (self.root/'runner.lock').open('a') as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
   try: yield
   finally: fcntl.flock(f,fcntl.LOCK_UN)
 def add(self,s,q,n=10,pages=3):
  url_for(s,q,n,pages); jid=sha(canon([s,q,n,pages]).encode())
  with self.db: self.db.execute('INSERT OR IGNORE INTO campaigns(id,source,q,n,pages) VALUES(?,?,?,?,?)',(jid,s,q,n,pages))
  return jid
 def put(self,b):
  h=sha(b); p=self.blobs/h
  if p.exists():
   if sha(p.read_bytes())!=h: raise ValueError('corrupt blob')
  else:
   fd,tmp=tempfile.mkstemp(dir=self.blobs)
   try:
    with os.fdopen(fd,'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,p)
    d=os.open(self.blobs,os.O_DIRECTORY)
    try: os.fsync(d)
    finally: os.close(d)
   finally:
    if os.path.exists(tmp): os.unlink(tmp)
  self.db.execute('INSERT OR IGNORE INTO blobs VALUES(?,?)',(h,len(b))); return h
 def request(self,s,url,limit,timeout):
  row=self.db.execute('SELECT due FROM cooldown WHERE source=?',(s,)).fetchone()
  if row and row[0]>self.clock(): raise RuntimeError('source cooldown; retry later')
  with self.db: self.db.execute('INSERT OR REPLACE INTO cooldown VALUES(?,?)',(s,self.clock()+BASE[s][1]))
  start=time.monotonic(); code,headers,b=self.transport(url,limit,timeout)
  if len(b)>limit: raise ValueError('oversize')
  if code in (429,503):
   retry=next((str(v) for k,v in headers.items() if k.lower()=='retry-after'),'60')
   with self.db: self.db.execute('INSERT OR REPLACE INTO cooldown VALUES(?,?)',(s,self.clock()+max(60,min(int(retry),86400)) if retry.isdigit() else self.clock()+60))
  return code,headers,b,int((time.monotonic()-start)*1000)
 def run(self,jid,online=False,max_requests=1,timeout=10):
  if not 1<=max_requests<=20 or not 1<=timeout<=30: raise ValueError('invalid budget')
  out=[]
  if not online: return {'mode':'offline','requests':0}
  with self.lock():
   for _ in range(max_requests):
    j=self.db.execute('SELECT * FROM campaigns WHERE id=?',(jid,)).fetchone()
    if not j: raise ValueError('unknown campaign')
    if j['state']=='done': break
    p=j['next_page']; s=j['source']; url=url_for(s,j['q'],j['n'],p,j['cursor']); code=None; h=None; ms=0
    try:
     code,headers,b,ms=self.request(s,url,MAX_META,timeout)
     with self.db: h=self.put(b)
     if code!=200: raise ValueError('HTTP '+str(code))
     rows,cursor=parse(s,b)
     if len(rows)>j['n']: raise ValueError('unexpected page size')
     with self.db:
      for r in rows:
       cur=self.db.execute('INSERT OR IGNORE INTO records(campaign,page,hash,pointer,payload,route) VALUES(?,?,?,?,?,?)',(jid,p,h,r['pointer'],canon(r),r['route']))
       if cur.rowcount:
        self.db.execute('INSERT INTO search_index VALUES(?,?,?,?)',('metadata',cur.lastrowid,r['title'],r['abstract']))
        from urllib.parse import urlsplit
        host=urlsplit(r['locator']).hostname if r['locator'].startswith('https://') else None
        if host: self.db.execute('INSERT OR IGNORE INTO candidates(host,example,source) VALUES(?,?,?)',(host,r['locator'],s))
      done=p>=j['pages'] or len(rows)<j['n'] or (s=='europepmc' and (not cursor or cursor==j['cursor'] or cursor=='*'))
      self.db.execute('UPDATE campaigns SET next_page=?,cursor=?,state=? WHERE id=?',(p+1,cursor,'done' if done else 'ready',jid))
      self.db.execute('INSERT INTO acquisitions(campaign,page,url,status,hash,at,detail,ms) VALUES(?,?,?,?,?,?,?,?)',(jid,p,url,code,h,self.clock(),'ok',ms))
     out.append({'page':p,'status':'ok','rows':len(rows),'hash':h})
     if done: break
    except Exception as e:
     with self.db: self.db.execute('INSERT INTO acquisitions(campaign,page,url,status,hash,at,detail,ms) VALUES(?,?,?,?,?,?,?,?)',(jid,p,url,code,h,self.clock(),type(e).__name__+': '+str(e)[:200],ms))
     out.append({'page':p,'status':'error','detail':str(e)[:200],'hash':h}); break
    if _+1<max_requests: self.sleep(BASE[s][1])
  return {'mode':'online','requests':len(out),'results':out}
 def document(self,rid,online=False,timeout=15):
  if not online: return {'mode':'offline','requests':0}
  if not 1<=timeout<=30: raise ValueError('invalid timeout')
  with self.lock():
   r=self.db.execute('SELECT records.*,campaigns.source FROM records JOIN campaigns ON campaigns.id=records.campaign WHERE records.id=?',(rid,)).fetchone()
   if not r: raise ValueError('unknown record')
   m=json.loads(r['payload']); doc=m.get('document')
   if not doc: raise ValueError('no supported public document')
   url=document_url(doc['kind'],doc['id']); h=None; code=None; ms=0
   try:
    code,headers,b,ms=self.request(r['source'],url,MAX_DOC,timeout)
    with self.db: h=self.put(b)
    if code!=200: raise ValueError('HTTP '+str(code))
    license=m['license']; body=''; fmt='pdf' if doc['kind']=='arxiv_pdf' else 'xml'
    if fmt=='pdf':
     if not b.startswith(b'%PDF-'): raise ValueError('not PDF')
    else:
     root=xml(b)
     if root.tag.split('}')[-1] not in ('article','article-set'): raise ValueError('not article XML')
     lic=root.find('.//license')
     if lic is not None: license=' '.join(' '.join(lic.itertext()).split())[:1000] or license
     body=' '.join(' '.join(el.itertext()) for el in root.findall('.//body'))
     if not body.strip(): raise ValueError('empty article body')
    with self.db:
     cur=self.db.execute('INSERT OR IGNORE INTO documents(record,hash,url,license,format) VALUES(?,?,?,?,?)',(rid,h,url,license,fmt))
     if cur.rowcount and body: self.db.execute('INSERT INTO search_index VALUES(?,?,?,?)',('document',cur.lastrowid,m['title'],body))
     self.db.execute('INSERT INTO acquisitions(campaign,page,url,status,hash,at,detail,ms) VALUES(?,?,?,?,?,?,?,?)',(r['campaign'],r['page'],url,code,h,self.clock(),'document',ms))
    return {'status':'ok','hash':h,'format':fmt,'license':license,'indexed':bool(body)}
   except Exception as e:
    with self.db: self.db.execute('INSERT INTO acquisitions(campaign,page,url,status,hash,at,detail,ms) VALUES(?,?,?,?,?,?,?,?)',(r['campaign'],r['page'],url,code,h,self.clock(),'document error: '+str(e)[:200],ms))
    return {'status':'error','hash':h,'detail':str(e)[:200]}
 def search(self,q,limit=20):
  if not 1<=limit<=100 or not q.strip() or len(q)>500: raise ValueError('invalid search')
  return [dict(r) for r in self.db.execute("SELECT kind,ref,title,snippet(search_index,3,'[',']','…',18) AS excerpt FROM search_index WHERE search_index MATCH ? LIMIT ?",(q,limit))]
 def records(self,route=None):
  if route not in (None,'ore','tailings'): raise ValueError('invalid route')
  return [dict(id=r['id'],campaign=r['campaign'],page=r['page'],snapshot_sha256=r['hash'],**json.loads(r['payload'])) for r in self.db.execute('SELECT * FROM records WHERE (? IS NULL OR route=?) ORDER BY id',(route,route))]
 def verify(self):
  return [h for h,n in self.db.execute('SELECT hash,size FROM blobs') if not (self.blobs/h).is_file() or (self.blobs/h).stat().st_size!=n or sha((self.blobs/h).read_bytes())!=h]+(['foreign keys'] if self.db.execute('PRAGMA foreign_key_check').fetchall() else [])
