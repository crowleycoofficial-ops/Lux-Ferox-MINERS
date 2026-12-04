"""Bounded offline cache benchmark for civil greenhouse observations only."""
import hashlib
import json
import platform
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from cybernetica import engine as thermal
from nidus_ferox.engine import sha
from nidus_ferox.models import require
from synapse.engine import freeze

SCHEMA='computatio.report.v1'
MODES=('sequential','threads','cached_sequential','cached_threads')
ROOT=Path(__file__).resolve().parents[1]

def fingerprint():
    # Conservative invalidation: hash the local implementation and validation dependencies.
    paths=('cybernetica/engine.py','nidus_ferox/models.py','nidus_ferox/engine.py','synapse/engine.py','registry.py','computatio/engine.py')
    return sha({'files':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},'runtime':sys.version,'platform':platform.platform(),'machine':platform.machine(),'libc':platform.libc_ver()})

def key(p,fp): return sha({'model':thermal.MODEL,'fingerprint':fp,'parameters':p})

def validate(request):
    require(isinstance(request,dict) and set(request)=={'jobs','workers'},'request fields')
    require(type(request['workers']) is int and 1<=request['workers']<=4,'workers')
    jobs=request['jobs']; require(isinstance(jobs,list) and 1<=len(jobs)<=64,'jobs')
    return {'jobs':[thermal.validate(p) for p in jobs],'workers':request['workers']}

class Cache:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(self.connect()) as c, c:
            c.execute('CREATE TABLE IF NOT EXISTS thermal_cache (key TEXT PRIMARY KEY, digest TEXT NOT NULL, payload TEXT NOT NULL)')
    def connect(self): return sqlite3.connect(self.path,timeout=10)
    def get(self,k,p):
        with closing(self.connect()) as c:
            row=c.execute('SELECT digest,payload FROM thermal_cache WHERE key=?',(k,)).fetchone()
        if row is None: return None
        digest,payload=row; r=json.loads(payload)
        require(sha(r)==digest and r['parameters']==p and r['check_passed'] is True,'cache integrity mismatch')
        return r
    def put(self,k,p,r):
        require(r['check_passed'] is True and r['parameters']==p,'uncacheable result')
        payload=json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)
        with closing(self.connect()) as c, c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT digest FROM thermal_cache WHERE key=?',(k,)).fetchone()
            if row is not None: require(row[0]==sha(r),'cache conflict')
            else:
                require(c.execute('SELECT count(*) FROM thermal_cache').fetchone()[0]<4096,'cache capacity reached')
                c.execute('INSERT INTO thermal_cache VALUES (?,?,?)',(k,sha(r),payload))
    def count(self):
        with closing(self.connect()) as c: return c.execute('SELECT count(*) FROM thermal_cache').fetchone()[0]

def _solve(p):
    result=thermal.run(p)
    require(result['check_passed'] is True,'upstream numerical check failed')
    return result

def run(request,mode='sequential',cache=None):
    p=validate(request); require(mode in MODES,'mode'); cached=mode.startswith('cached_')
    require(not cached or isinstance(cache,Cache),'cache required')
    start=time.perf_counter_ns(); cpu=time.process_time_ns(); fp=fingerprint()
    jobs=p['jobs']; ks=[key(j,fp) for j in jobs]; unique=dict(zip(ks,jobs)); results={}; hits=0
    if cached:
        for k,j in unique.items():
            r=cache.get(k,j)
            if r is not None: results[k]=r; hits+=1
        work=[(k,j) for k,j in unique.items() if k not in results]
    else: work=list(zip(ks,jobs))
    def compute(item): return item[0],_solve(item[1])
    if mode.endswith('threads'):
        with ThreadPoolExecutor(max_workers=p['workers']) as pool: done=list(pool.map(compute,work))
    else: done=list(map(compute,work))
    if cached:
        for k,r in done: cache.put(k,unique[k],r); results[k]=r
        ordered=[results[k] for k in ks]
    else: ordered=[r for k,r in done]
    report={'schema':SCHEMA,'mode':mode,'fingerprint':fp,'requested':len(jobs),'unique':len(unique),'solver_calls':len(work),'persistent_hits_unique':hits,'batch_duplicates_avoided':len(jobs)-len(unique) if cached else 0,'result_sha256':[sha(r) for r in ordered],'physical_validations':0}
    report['measurements']={'wall_ns':time.perf_counter_ns()-start,'process_cpu_ns':time.process_time_ns()-cpu}
    return report
