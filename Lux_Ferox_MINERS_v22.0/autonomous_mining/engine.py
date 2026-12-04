"""Lot 06: bounded, persistent local orchestration over the lot 05 store."""
import contextlib, fcntl, json, re, time, urllib.parse
from pathlib import Path
from industrial_mining.engine import Industrial
from industrial_mining.sources import ACTIVE,request_url,group
from industrial_mining.assay import characterize
from mining.engine import sha,canon
from .feeds import members,MAX_ARCHIVE,FEEDS

VERSION='dispatch.v1'
RULES={
 'tech':r'prototype|demonstrator|device|dispositif', 'science':r'experiment|study|research|étude', 'code':r'algorithm|software|library|logiciel|python', 'patent':r'patent|brevet|invention', 'legacy':r'archive|historical|historique', 'failure':r'fail(?:ure|ed)?|limitation|negative result|échec|contradiction', 'math':r'equation|theorem|numerical|équation|math', 'material':r'material|alloy|polymer|composite|alliage', 'energy':r'energy|heat|thermal|battery|énergie|chaleur', 'bio':r'biomimetic|biological|biomimét', 'process':r'manufactur|recycl|process|fabrication', 'robotics':r'robot|actuator|automation|actionneur', 'frontier':r'preprint|emerging|prépublication', 'resource':r'resource|supply|cost|coût', 'data':r'dataset|benchmark|data set|jeu de données'}
SOURCE_MINER={'wipo':'patent','epo':'patent','github':'code','softwareheritage':'code','internetarchive':'legacy','arxiv':'frontier','nasa':'tech','nvidia':'tech','siggraph':'tech','hackster':'tech','instructables':'process'}

def routes(source,text):
    matched=[k for k,p in RULES.items() if re.search(p,text,re.I)]
    main=SOURCE_MINER.get(source) or (matched[0] if matched else 'science')
    return [main]+[k for k in matched if k!=main][:4]

class Autonomous:
    def __init__(self,root,fetch=None,clock=time.time):
        self.e=Industrial(root,clock=clock,**({'fetch':fetch} if fetch else {})); self.db=self.e.db; self.clock=clock
        self.db.executescript('''CREATE TABLE IF NOT EXISTS auto_feeds(id TEXT PRIMARY KEY,source TEXT,locator TEXT,license TEXT,hash TEXT REFERENCES blobs(hash),state TEXT);
        CREATE TABLE IF NOT EXISTS auto_members(feed TEXT REFERENCES auto_feeds(id),ordinal INTEGER,locator TEXT,document TEXT REFERENCES documents(id),reason TEXT,PRIMARY KEY(feed,ordinal));
        CREATE TABLE IF NOT EXISTS auto_dispatch(id TEXT PRIMARY KEY,kind TEXT,origin TEXT,miner TEXT,version TEXT,payload TEXT);
        CREATE TABLE IF NOT EXISTS auto_prospects(host TEXT,origin TEXT,locator TEXT,state TEXT DEFAULT 'CANDIDATE',PRIMARY KEY(host,origin,locator));
        CREATE TABLE IF NOT EXISTS auto_recovery(id TEXT PRIMARY KEY,origin TEXT,version TEXT,state TEXT,payload TEXT);
        CREATE TABLE IF NOT EXISTS auto_byproducts(id TEXT PRIMARY KEY,origin TEXT,version TEXT,payload TEXT);
        CREATE TABLE IF NOT EXISTS auto_cursors(id TEXT PRIMARY KEY,cursor TEXT,state TEXT);
        CREATE TABLE IF NOT EXISTS auto_cycles(id INTEGER PRIMARY KEY,at REAL,duration REAL,payload TEXT);''')
    def close(self): self.e.close()
    @contextlib.contextmanager
    def lock(self):
        with (self.e.root/'autonomous.lock').open('a') as f:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            try: yield
            finally: fcntl.flock(f,fcntl.LOCK_UN)
    def ingest(self,source,locator,license,body):
        if source not in FEEDS or not locator.strip() or len(locator)>1500 or not license.strip() or len(license)>2000 or len(body)>MAX_ARCHIVE: raise ValueError('invalid feed')
        h=sha(body); fid=sha(canon([source,locator,license,h]).encode())
        with self.e.lock(),self.db:
            self.e.put(body); self.db.execute('INSERT OR IGNORE INTO auto_feeds VALUES(?,?,?,?,?,?)',(fid,source,locator,license,h,'pending'))
        if self.db.execute('SELECT state FROM auto_feeds WHERE id=?',(fid,)).fetchone()[0]=='done': return fid
        try:
            for i,(name,fmt,b,reason) in enumerate(members(locator,body)):
                if self.db.execute('SELECT 1 FROM auto_members WHERE feed=? AND ordinal=?',(fid,i)).fetchone(): continue
                loc=locator+'#member='+str(i)+':'+name[:300]; did=None
                if b is not None: did=self.e.import_bytes(source,loc,license,fmt,b)
                with self.db: self.db.execute('INSERT OR IGNORE INTO auto_members VALUES(?,?,?,?,?)',(fid,i,loc,did,reason))
        except (ValueError,OSError,__import__('zipfile').BadZipFile) as exc:
            with self.db: self.db.execute('INSERT OR IGNORE INTO auto_members VALUES(?,?,?,?,?)',(fid,-1,locator,None,type(exc).__name__))
        with self.db: self.db.execute("UPDATE auto_feeds SET state='done' WHERE id=?",(fid,))
        return fid
    def inbox(self,source,folder,license='UNKNOWN',max_files=4):
        if not 1<=max_files<=20: raise ValueError('invalid inbox limit')
        folder=Path(folder); out=[]
        if not folder.is_dir(): return out
        for p in sorted(folder.iterdir()):
            if len(out)>=max_files: break
            if p.is_symlink() or not p.is_file() or p.name.startswith('.') or p.suffix.lower() not in ('.zip','.xml','.pdf','.csv','.txt') or p.stat().st_size>MAX_ARCHIVE: continue
            before=p.stat(); b=p.read_bytes(); after=p.stat()
            if len(b)>MAX_ARCHIVE or (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns): continue
            loc='inbox:'+source+'/'+p.name; fid=sha(canon([source,loc,license,sha(b)]).encode())
            if self.db.execute("SELECT 1 FROM auto_feeds WHERE id=? AND state='done'",(fid,)).fetchone(): continue
            out.append(self.ingest(source,loc,license,b))
        return out
    def schedule(self,campaigns):
        added=0
        for c in campaigns:
            source,q=c['source'],c['query']; n,pages=c.get('limit',10),c.get('pages',1); seconds=c.get('period_seconds',86400)
            if not isinstance(seconds,int) or seconds<3600: raise ValueError('period must be >= 3600')
            request_url(source,q,n,pages); bucket=int(self.clock())//seconds
            jid=sha(canon(['periodic.v1',source,q,n,pages,seconds,bucket]).encode())
            with self.db: added+=self.db.execute('INSERT OR IGNORE INTO jobs(id,source,q,n,pages) VALUES(?,?,?,?,?)',(jid,source,q,n,pages)).rowcount
        return added
    def dispatch(self,limit=100):
        count=0
        # Fair bounded batches per stream; no generated scientific assertions.
        for kind,sql in [('notice',"SELECT n.id,n.payload,j.source,n.hash,n.pointer FROM notices n JOIN jobs j ON n.job=j.id WHERE NOT EXISTS (SELECT 1 FROM auto_dispatch a WHERE a.kind='notice' AND a.origin=CAST(n.id AS TEXT) AND a.version=?) ORDER BY n.id LIMIT ?"),('assay',"SELECT a.id,a.hash,d.source,d.hash,d.locator FROM assays a JOIN documents d ON a.document=d.id WHERE NOT EXISTS (SELECT 1 FROM auto_dispatch x WHERE x.kind='assay' AND x.origin=a.id AND x.version=?) ORDER BY a.rowid LIMIT ?")]:
            for r in self.db.execute(sql,(VERSION,limit)).fetchall():
                origin=str(r[0]); data=json.loads(r[1]) if kind=='notice' else json.loads((self.e.blobs/r[1]).read_bytes()); text=' '.join(str(data.get(k,'')) for k in ('title','abstract','text'))[:100000]
                for miner in routes(r[2],text):
                    payload={'schema':VERSION,'miner':miner+'-miner','kind':kind,'origin':origin,'source':r[2],'raw_sha256':r[3],'pointer':r[4],'status':'CANDIDATE_UNVERIFIED'}
                    ident=sha(canon(payload).encode())
                    with self.db: count+=self.db.execute('INSERT OR IGNORE INTO auto_dispatch VALUES(?,?,?,?,?,?)',(ident,kind,origin,miner,VERSION,canon(payload))).rowcount
                locs=[str(data.get('locator',''))]+re.findall(r'https://[^\s<>"\]]+',text)[:20]
                for loc in locs:
                    try: host=urllib.parse.urlsplit(loc).hostname
                    except ValueError: continue
                    if host and len(host)<254 and re.fullmatch(r'[a-z0-9.-]+',host,re.I):
                        with self.db: self.db.execute('INSERT OR IGNORE INTO auto_prospects(host,origin,locator,state) VALUES(?,?,?,?)',(host,kind+':'+origin,loc[:2048],'KNOWN_ADAPTER_HOST' if host in {group(x) for x in ACTIVE} else 'CANDIDATE'))
        return count
    def recover(self,limit=10,ocr=False):
        from .recovery import recover_assay
        count=0; version='recovery.v1.ocr' if ocr else 'recovery.v1'
        for r in self.db.execute("SELECT a.id,a.hash,a.document,d.hash AS raw,d.format FROM assays a JOIN documents d ON a.document=d.id WHERE a.route IN ('mixed','tailings') AND NOT EXISTS (SELECT 1 FROM auto_recovery r WHERE r.origin=a.id AND r.version=?) ORDER BY a.rowid LIMIT ?",(version,limit)).fetchall():
            data=json.loads((self.e.blobs/r['hash']).read_bytes()); payload=recover_assay(data,r['format'],self.e.blobs/r['raw'],ocr); payload.update(origin=r['id'],raw_sha256=r['raw'],version=version)
            ident=sha(canon([r['id'],version]).encode())
            with self.db: count+=self.db.execute('INSERT OR IGNORE INTO auto_recovery VALUES(?,?,?,?,?)',(ident,r['id'],version,payload['state'],canon(payload))).rowcount
        return count
    def reinject(self,limit=100):
        """Recovered material is routed back to specialist queues, never promoted to evidence."""
        count=0
        for r in self.db.execute("SELECT id,origin,payload FROM auto_recovery r WHERE state='CANDIDATES_RECOVERED' AND NOT EXISTS (SELECT 1 FROM auto_dispatch d WHERE d.kind='recovery' AND d.origin=r.id AND d.version=?) ORDER BY rowid LIMIT ?",(VERSION,limit)).fetchall():
            data=json.loads(r['payload']); source=self.db.execute('SELECT d.source FROM assays a JOIN documents d ON a.document=d.id WHERE a.id=?',(r['origin'],)).fetchone()[0]
            text=canon(data.get('candidates',[]))+canon(data.get('ocr',[]));
            with self.db:
                for miner in routes(source,text[:100000]):
                    p={'schema':VERSION,'miner':miner+'-miner','kind':'recovery','origin':r['id'],'source':source,'parent_assay':r['origin'],'raw_sha256':data['raw_sha256'],'status':'CANDIDATE_UNVERIFIED'}
                    count+=self.db.execute('INSERT OR IGNORE INTO auto_dispatch VALUES(?,?,?,?,?,?)',(sha(canon(p).encode()),'recovery',r['id'],miner,VERSION,canon(p))).rowcount
        return count
    def byproducts(self,limit=100):
        count=0
        for r in self.db.execute("SELECT id,hash FROM assays a WHERE NOT EXISTS (SELECT 1 FROM auto_byproducts b WHERE b.origin=a.id AND b.version='byproducts.v1') ORDER BY rowid LIMIT ?",(limit,)).fetchall():
            d=json.loads((self.e.blobs/r['hash']).read_bytes()); text=d.get('text',''); hits=[]
            for m in re.finditer(r'[^\n.!?]{0,120}\b(?:unexpected|however|limitation|failed|negative|by.product|inattendu|limite|échec)\b[^\n.!?]{0,160}',text,re.I):
                hits.append({'offset':m.start(),'excerpt':m.group()});
                if len(hits)>=20: break
            p={'origin':r['id'],'assay_sha256':r['hash'],'status':'UNVERIFIED_CANDIDATES','hits':hits}; ident=sha(canon([r['id'],'byproducts.v1']).encode())
            with self.db: count+=self.db.execute('INSERT OR IGNORE INTO auto_byproducts VALUES(?,?,?,?)',(ident,r['id'],'byproducts.v1',canon(p))).rowcount
        return count
    def tick(self,config,online=False,ocr=False):
        started=time.monotonic()
        budget=config.get('assay_limit',4)
        if not isinstance(budget,int) or not 0<=budget<=20: raise ValueError('assay_limit')
        for k,maximum in [('campaigns',100),('inboxes',20),('sftp',4),('google_wo',4)]:
            if not isinstance(config.get(k,[]),list) or len(config.get(k,[]))>maximum: raise ValueError('config bound: '+k)
        with self.lock():
            scheduled=self.schedule(config.get('campaigns',[])); imports=0; feed_errors=[]
            for f in config.get('inboxes',[]):
                try: imports+=len(self.inbox(f['source'],f['path'],f.get('license','UNKNOWN'),f.get('max_files',4)))
                except Exception as e: feed_errors.append(type(e).__name__)
            # Remote feeds are opt-in, authenticated and limited. Errors never stop local recovery.
            if online:
                from .feeds import sync_sftp,google_wo
                import os
                for f in config.get('sftp',[]):
                    try:
                        sync_sftp(f['path'],f['host'],f['user'],f['remote'],f['known_hosts'],os.getenv('MINERS_SFTP_KEY'),f.get('max_files',4))
                        imports+=len(self.inbox(f['source'],f['path'],f.get('license','UNKNOWN'),f.get('max_files',4)))
                    except Exception as e: feed_errors.append(type(e).__name__)
                for f in config.get('google_wo',[]):
                    try:
                        # One bounded page per config per tick, stable cursor, no new query on completion.
                        key=sha(canon(f).encode()); r=self.db.execute('SELECT cursor,state FROM auto_cursors WHERE id=?',(key,)).fetchone()
                        if r and r['state']=='done': continue
                        after=r['cursor'] if r else ''; limit=f.get('limit',100)
                        body,cursor,n=google_wo(f['project'],f['term'],f['start'],f['end'],after,limit,f['max_bytes'])
                        if n and cursor<=after: raise ValueError('cursor did not advance')
                        if n: self.ingest('wipo','bigquery:patents-public-data.patents.publications/'+key+'/'+sha(after.encode())+'.csv','CC-BY-4.0; Google/IFI CLAIMS; dataset metadata',body); imports+=1
                        with self.db: self.db.execute('INSERT OR REPLACE INTO auto_cursors VALUES(?,?,?)',(key,cursor,'done' if n<limit else 'ready'))
                    except Exception as e: feed_errors.append(type(e).__name__)
            net=self.e.tick(online,config.get('workers',4),config.get('max_requests',4),config.get('daily',40))
            budget=config.get('assay_limit',4)
            if not 0<=budget<=20: raise ValueError('assay_limit')
            ids=self.db.execute('SELECT id FROM documents d WHERE NOT EXISTS (SELECT 1 FROM assays a WHERE a.document=d.id) ORDER BY rowid LIMIT ?',(budget,)).fetchall()
            assays=[characterize(self.e,r[0]) for r in ids]
            result={'scheduled':scheduled,'imports':imports,'feed_errors':feed_errors,'network':net,'assays':len(assays),'dispatch':self.dispatch(),'recovery':self.recover(min(budget,4),ocr),'reinject':self.reinject(),'byproducts':self.byproducts(),'elapsed_s':time.monotonic()-started}
            with self.db: self.db.execute('INSERT INTO auto_cycles(at,duration,payload) VALUES(?,?,?)',(self.clock(),result['elapsed_s'],canon(result)))
            return result
    def stats(self):
        return {t:self.db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ('jobs','notices','documents','assays','auto_feeds','auto_members','auto_dispatch','auto_prospects','auto_recovery','auto_byproducts','auto_cycles')}
