"""Lot 03: bounded, explicit, single-runner metadata acquisition."""
import contextlib, datetime, fcntl, hashlib, json, os, sqlite3, tempfile, time
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request, ProxyHandler
from urllib.error import HTTPError
from .sources import SOURCES, url_for, parse
MAX_BYTES=4*1024*1024
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def http_fetch(url,headers,timeout):
    opener=build_opener(ProxyHandler({}),NoRedirect())
    req=Request(url,headers={'Accept':'application/json','Accept-Encoding':'identity','User-Agent':'LuxFerox-Miners/1.2',**headers})
    try:
        with opener.open(req,timeout=timeout) as r:
            if r.headers.get('Content-Encoding','identity').lower()!='identity': raise ValueError('unsupported encoding')
            body=r.read(MAX_BYTES+1)
            if len(body)>MAX_BYTES: raise ValueError('response too large')
            return r.status,dict(r.headers.items()),body
    except HTTPError as e:
        with e: return e.code,dict(e.headers.items()),b''
def utc(t): return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
class Engine:
    def __init__(self,root,fetch=http_fetch,clock=time.time):
        self.root=Path(root); self.root.mkdir(parents=True,exist_ok=True); self.blobs=self.root/'ore'; self.blobs.mkdir(exist_ok=True)
        self.fetch=fetch; self.clock=clock; self.db=sqlite3.connect(self.root/'mining.sqlite3',timeout=10); self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON'); self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, source TEXT NOT NULL, query TEXT NOT NULL, n INTEGER NOT NULL, interval INTEGER NOT NULL, due REAL NOT NULL, failures INTEGER NOT NULL DEFAULT 0, etag TEXT, modified TEXT, snapshot TEXT);
        CREATE TABLE IF NOT EXISTS snapshots(hash TEXT PRIMARY KEY, size INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, job TEXT REFERENCES jobs(id), at REAL, status TEXT, http INTEGER, hash TEXT REFERENCES snapshots(hash), ms INTEGER, bytes INTEGER, detail TEXT);
        CREATE TABLE IF NOT EXISTS items(hash TEXT REFERENCES snapshots(hash), source TEXT, pointer TEXT, payload TEXT, route TEXT, PRIMARY KEY(hash,source,pointer));
        CREATE TABLE IF NOT EXISTS source_state(source TEXT PRIMARY KEY, next_at REAL NOT NULL);''')
    def close(self): self.db.close()
    @contextlib.contextmanager
    def lock(self):
        with (self.root/'runner.lock').open('a') as f:
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError: raise RuntimeError('runner already active')
            try: yield
            finally: fcntl.flock(f,fcntl.LOCK_UN)
    def add(self,source,query,n=10,interval=3600):
        url_for(source,query,n)
        if not isinstance(interval,int) or interval<60: raise ValueError('interval >=60 seconds')
        jid=sha(canon([source,query,n,interval]).encode())
        with self.db: self.db.execute('INSERT OR IGNORE INTO jobs(id,source,query,n,interval,due) VALUES(?,?,?,?,?,?)',(jid,source,query,n,interval,self.clock()))
        return jid
    def put(self,body):
        h=sha(body); dest=self.blobs/h
        if dest.exists():
            if sha(dest.read_bytes())!=h: raise ValueError('existing blob corrupt')
        else:
            fd,tmp=tempfile.mkstemp(dir=self.blobs)
            try:
                with os.fdopen(fd,'wb') as f: f.write(body); f.flush(); os.fsync(f.fileno())
                os.replace(tmp,dest)
                dfd=os.open(self.blobs,os.O_DIRECTORY)
                try: os.fsync(dfd)
                finally: os.close(dfd)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        self.db.execute('INSERT OR IGNORE INTO snapshots VALUES(?,?)',(h,len(body)))
        return h
    def event(self,j,at,status,http=None,h=None,ms=0,n=0,detail=''):
        self.db.execute('INSERT INTO events(job,at,status,http,hash,ms,bytes,detail) VALUES(?,?,?,?,?,?,?,?)',(j,at,status,http,h,ms,n,detail))
    def tick(self,online=False,max_jobs=5,timeout=10):
        if not 1<=max_jobs<=25 or not 1<=timeout<=30: raise ValueError('invalid budget')
        if not online: return {'mode':'offline','due':self.db.execute('SELECT count(*) FROM jobs WHERE due<=?',(self.clock(),)).fetchone()[0],'requests':0}
        done=[]
        with self.lock():
            jobs=self.db.execute('SELECT * FROM jobs WHERE due<=? ORDER BY due,id',(self.clock(),)).fetchall()
            for j in jobs:
                if len(done)>=max_jobs: break
                now=self.clock(); state=self.db.execute('SELECT next_at FROM source_state WHERE source=?',(j['source'],)).fetchone()
                if state and state[0]>now: continue
                with self.db:
                    self.db.execute('INSERT OR REPLACE INTO source_state VALUES(?,?)',(j['source'],now+SOURCES[j['source']]['interval']))
                    self.event(j['id'],now,'started')
                start=time.monotonic(); code=None; h=None; n=0; headers={}
                try:
                    req={}
                    if j['etag']: req['If-None-Match']=j['etag']
                    if j['modified']: req['If-Modified-Since']=j['modified']
                    code,headers,body=self.fetch(url_for(j['source'],j['query'],j['n']),req,timeout)
                    headers={k.lower():v for k,v in headers.items()}
                    n=len(body)
                    if n>MAX_BYTES: raise ValueError('response too large')
                    if code==304:
                        if not j['snapshot'] or not (self.blobs/j['snapshot']).is_file() or sha((self.blobs/j['snapshot']).read_bytes())!=j['snapshot']: raise ValueError('304 without intact snapshot')
                        h=j['snapshot']; status='not_modified'; rows=[]
                    elif code==200:
                        if 'json' not in headers.get('content-type','').lower(): raise ValueError('not JSON')
                        rows=list(parse(j['source'],json.loads(body))); status='ok'
                    else: raise ValueError('HTTP status '+str(code))
                    with self.db:
                        if code==200:
                            h=self.put(body)
                            for row in rows:
                                self.db.execute('INSERT OR IGNORE INTO items VALUES(?,?,?,?,?)',(h,j['source'],row['pointer'],canon(row),row['route']))
                        self.db.execute('UPDATE jobs SET due=?,failures=0,etag=?,modified=?,snapshot=? WHERE id=?',(self.clock()+j['interval'],headers.get('etag',j['etag'] if code==304 else None),headers.get('last-modified',j['modified'] if code==304 else None),h,j['id']))
                        self.event(j['id'],now,status,code,h,int((time.monotonic()-start)*1000),n)
                except Exception as e:
                    status='error'; wait=min(86400,60*2**min(j['failures'],10)); retry=headers.get('retry-after','')
                    if retry.isdigit(): wait=max(wait,min(int(retry),86400))
                    else:
                        try:
                            from email.utils import parsedate_to_datetime
                            wait=max(wait,min(86400,parsedate_to_datetime(retry).timestamp()-self.clock()))
                        except (ValueError,TypeError,OverflowError): pass
                    with self.db:
                        self.db.execute('UPDATE jobs SET due=?,failures=failures+1 WHERE id=?',(self.clock()+wait,j['id']))
                        if code in (429,503): self.db.execute('INSERT OR REPLACE INTO source_state VALUES(?,?)',(j['source'],self.clock()+wait))
                        self.event(j['id'],now,status,code,None,int((time.monotonic()-start)*1000),n,type(e).__name__)
                done.append({'job':j['id'],'status':status,'http':code})
        return {'mode':'online','requests':len(done),'results':done}
    def export(self,route):
        if route not in ('ore','tailings'): raise ValueError('invalid route')
        return [{'snapshot_sha256':r['hash'],'source':r['source'],**json.loads(r['payload'])} for r in self.db.execute('SELECT * FROM items WHERE route=? ORDER BY hash,source,pointer',(route,))]
    def stats(self):
        rows=self.db.execute("SELECT status,count(*) n,sum(bytes) b FROM events GROUP BY status").fetchall()
        return {'jobs':self.db.execute('SELECT count(*) FROM jobs').fetchone()[0],'snapshots':self.db.execute('SELECT count(*) FROM snapshots').fetchone()[0],'routes':dict(self.db.execute('SELECT route,count(*) FROM items GROUP BY route')),'events':[dict(r) for r in rows]}
    def verify(self):
        errors=[]
        for h,n in self.db.execute('SELECT hash,size FROM snapshots'):
            p=self.blobs/h
            if not p.is_file() or p.stat().st_size!=n or sha(p.read_bytes())!=h: errors.append(h)
        if self.db.execute('PRAGMA foreign_key_check').fetchall(): errors.append('foreign keys')
        return errors
