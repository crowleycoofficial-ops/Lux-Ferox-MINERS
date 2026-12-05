"""Single writer, bounded parallel network acquisition. No network by default."""
import concurrent.futures as cf
import contextlib, email.utils, fcntl, json, os, re, sqlite3, tempfile, time
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError
from mining.engine import NoRedirect, canon, sha
from .sources import ACTIVE, MANUAL, group, interval, request_url, decode

LIMIT=4*1024*1024

def transport(source,url,limit,timeout):
    headers={'User-Agent':'LuxFerox-Miners/1.4','Accept-Encoding':'identity','Accept':'application/xml' if source=='epo' else '*/*'}
    if source=='epo':
        token=os.getenv('EPO_OPS_TOKEN','')
        if not token or not re.fullmatch(r'[A-Za-z0-9._~+/-]+=*',token): raise ValueError('EPO_OPS_TOKEN missing or invalid')
        headers['Authorization']='Bearer '+token
    try: r=build_opener(ProxyHandler({}),NoRedirect()).open(Request(url,headers=headers),timeout=timeout)
    except HTTPError as e: r=e
    with r:
        if r.headers.get('Content-Encoding','identity').lower()!='identity': raise ValueError('unsupported encoding')
        data=r.read(limit+1)
        if len(data)>limit: raise ValueError('response exceeds bound')
        return r.code,dict(r.headers.items()),data

def retry_after(headers,now):
    value=next((str(v) for k,v in headers.items() if k.lower()=='retry-after'),'')
    try:
        delay=int(value) if value.isdigit() else email.utils.parsedate_to_datetime(value).timestamp()-now
        return max(60,delay)
    except (ValueError,TypeError,OverflowError): return 60

class Industrial:
    def __init__(self,root,fetch=transport,clock=time.time):
        self.root=Path(root); self.root.mkdir(parents=True,exist_ok=True); self.blobs=self.root/'blobs'; self.blobs.mkdir(exist_ok=True)
        self.db=sqlite3.connect(self.root/'industrial.sqlite3',timeout=10); self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON'); self.db.execute('PRAGMA journal_mode=WAL')
        self.fetch=fetch; self.clock=clock
        self.db.executescript('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,source TEXT,q TEXT,n INTEGER,pages INTEGER,page INTEGER DEFAULT 1,cursor TEXT,state TEXT DEFAULT 'ready');
        CREATE TABLE IF NOT EXISTS blobs(hash TEXT PRIMARY KEY,size INTEGER);
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,job TEXT REFERENCES jobs(id),host TEXT,url TEXT,at REAL,state TEXT,http INTEGER,hash TEXT REFERENCES blobs(hash),detail TEXT);
        CREATE INDEX IF NOT EXISTS attempts_host_at ON attempts(host,at);
        CREATE TABLE IF NOT EXISTS cooldown(host TEXT PRIMARY KEY,due REAL);
        CREATE TABLE IF NOT EXISTS notices(id INTEGER PRIMARY KEY,job TEXT REFERENCES jobs(id),page INTEGER,pointer TEXT,hash TEXT REFERENCES blobs(hash),payload TEXT,route TEXT,UNIQUE(job,page,pointer));
        CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,source TEXT,locator TEXT,license TEXT,hash TEXT REFERENCES blobs(hash),format TEXT);
        CREATE TABLE IF NOT EXISTS assays(id TEXT PRIMARY KEY,document TEXT REFERENCES documents(id),version TEXT,hash TEXT REFERENCES blobs(hash),route TEXT);
        CREATE VIRTUAL TABLE IF NOT EXISTS assay_index USING fts5(id UNINDEXED,body);''')
    def close(self): self.db.close()
    @contextlib.contextmanager
    def lock(self):
        with (self.root/'runner.lock').open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            try: yield
            finally: fcntl.flock(f,fcntl.LOCK_UN)
    def put(self,b):
        h=sha(b); p=self.blobs/h
        if p.exists():
            if sha(p.read_bytes())!=h: raise ValueError('corrupt blob')
        else:
            fd,tmp=tempfile.mkstemp(dir=self.blobs)
            try:
                with os.fdopen(fd,'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,p)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        self.db.execute('INSERT OR IGNORE INTO blobs VALUES(?,?)',(h,len(b))); return h
    def add(self,source,q,n=10,pages=3):
        request_url(source,q,n,pages); jid=sha(canon([source,q,n,pages]).encode())
        with self.db: self.db.execute('INSERT OR IGNORE INTO jobs(id,source,q,n,pages) VALUES(?,?,?,?,?)',(jid,source,q,n,pages))
        return jid
    def tick(self,online=False,workers=4,max_requests=8,daily=40,timeout=10):
        if not 1<=workers<=8 or not 1<=max_requests<=32 or not 1<=daily<=1000 or not 1<=timeout<=30: raise ValueError('invalid budget')
        if not online: return {'mode':'offline','requests':0,'results':[]}
        results=[]
        with self.lock(),cf.ThreadPoolExecutor(max_workers=workers) as pool:
            # At most one request per host per tick, including Crossref proxies.
            now=self.clock(); selected=[]; seen=set()
            for j in self.db.execute("SELECT * FROM jobs WHERE state='ready' ORDER BY COALESCE((SELECT MAX(a.at) FROM attempts a WHERE a.job=jobs.id),0),id").fetchall():
                host=group(j['source'])
                if host in seen: continue
                if self.db.execute('SELECT 1 FROM cooldown WHERE host=? AND due>?',(host,now)).fetchone(): continue
                if self.db.execute('SELECT COUNT(*) FROM attempts WHERE host=? AND at>?',(host,now-86400)).fetchone()[0]>=daily: continue
                if j['source']=='epo' and not os.getenv('EPO_OPS_TOKEN'): continue
                url=request_url(j['source'],j['q'],j['n'],j['page'],j['cursor'])
                with self.db:
                    aid=self.db.execute("INSERT INTO attempts(job,host,url,at,state) VALUES(?,?,?,?,'reserved')",(j['id'],host,url,now)).lastrowid
                    self.db.execute('INSERT OR REPLACE INTO cooldown VALUES(?,?)',(host,now+interval(j['source'])))
                selected.append((aid,j,host,url)); seen.add(host)
                if len(selected)>=min(workers,max_requests): break
            fs={pool.submit(self.fetch,j['source'],url,LIMIT,timeout):(aid,j,host) for aid,j,host,url in selected}
            for f in cf.as_completed(fs):
                aid,j,host=fs[f]; code=None; h=None; state='error'; detail=''; nrows=0
                try:
                    code,headers,b=f.result()
                    if len(b)>LIMIT: raise ValueError('oversize')
                    with self.db: h=self.put(b)
                    if code in (429,503):
                        with self.db: self.db.execute('INSERT OR REPLACE INTO cooldown VALUES(?,?)',(host,self.clock()+retry_after(headers,self.clock())))
                    if code!=200: raise ValueError('HTTP '+str(code))
                    rows,cursor=decode(j['source'],b)
                    if len(rows)>j['n']: raise ValueError('unexpected page size')
                    with self.db:
                        for r in rows: self.db.execute('INSERT OR IGNORE INTO notices(job,page,pointer,hash,payload,route) VALUES(?,?,?,?,?,?)',(j['id'],j['page'],r['pointer'],h,canon(r),r['route']))
                        done=j['page']>=j['pages'] or len(rows)<j['n'] or (j['source']=='europepmc' and (not cursor or cursor==j['cursor'] or cursor=='*'))
                        self.db.execute('UPDATE jobs SET page=?,cursor=?,state=? WHERE id=?',(j['page']+1,cursor,'done' if done else 'ready',j['id']))
                        state='ok'; nrows=len(rows)
                        self.db.execute('UPDATE attempts SET state=?,http=?,hash=?,detail=? WHERE id=?',(state,code,h,'',aid))
                except Exception as e:
                    # No exception messages from transports: they could contain credentials.
                    detail=type(e).__name__
                    with self.db: self.db.execute('UPDATE attempts SET state=?,http=?,hash=?,detail=? WHERE id=?',(state,code,h,detail,aid))
                finally:
                    with self.db: self.db.execute('UPDATE cooldown SET due=MAX(due,?) WHERE host=?',(self.clock()+interval(j['source']),host))
                results.append(dict(job=j['id'],source=j['source'],state=state,http=code,hash=h,rows=nrows,detail=detail))
        return {'mode':'online','requests':len(results),'results':results}
    def import_bytes(self,source,locator,license,fmt,b):
        if source not in (*ACTIVE,*MANUAL,'local') or fmt not in ('pdf','xml','csv','text') or not locator.strip() or len(locator)>2048 or len(license)>2000 or len(b)>24*1024*1024: raise ValueError('invalid import')
        with self.lock(),self.db:
            h=self.put(b); did=sha(canon([source,locator,license,fmt,h]).encode()); self.db.execute('INSERT OR IGNORE INTO documents VALUES(?,?,?,?,?,?)',(did,source,locator,license or 'UNKNOWN',h,fmt))
        return did
    def import_deep(self,root,document):
        root=Path(root).resolve()
        with contextlib.closing(sqlite3.connect((root/'deep.sqlite3').as_uri()+'?mode=ro',uri=True)) as db:
            row=db.execute('SELECT c.source,d.url,d.license,d.format,d.hash FROM documents d JOIN records r ON r.id=d.record JOIN campaigns c ON c.id=r.campaign WHERE d.id=?',(document,)).fetchone()
        if not row or not re.fullmatch('[a-f0-9]{64}',row[4]): raise ValueError('unknown document')
        path=root/'blobs'/row[4]
        if path.stat().st_size>24*1024*1024: raise ValueError('oversize')
        b=path.read_bytes()
        if sha(b)!=row[4]: raise ValueError('corrupt source blob')
        return self.import_bytes(*row[:4],b)
    def verify(self):
        return [h for h,n in self.db.execute('SELECT hash,size FROM blobs') if not (self.blobs/h).is_file() or (self.blobs/h).stat().st_size!=n or sha((self.blobs/h).read_bytes())!=h]+(['foreign keys'] if self.db.execute('PRAGMA foreign_key_check').fetchall() else [])
