"""Headless persistent experimental state. No arbitrary code, network or hardware actions."""
import re, sqlite3, tempfile, time
from contextlib import closing, contextmanager
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import registry
from . import models

VERSION='nidus.world.v1'; MAX_JOBS=16; MAX_WORKERS=4; MAX_BLOB=16*1024*1024
require=models.require

def sha(obj): return registry.digest(registry.canonical(obj))
def branch_name(s):
    require(isinstance(s,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,48}',s),'invalid branch'); return s

class World:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.conn() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS objects(id TEXT PRIMARY KEY, payload BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS states(id TEXT PRIMARY KEY REFERENCES objects(id), parent TEXT REFERENCES states(id));
            CREATE TABLE IF NOT EXISTS branches(name TEXT PRIMARY KEY, head TEXT NOT NULL REFERENCES states(id));''')
    @contextmanager
    def conn(self):
        with closing(sqlite3.connect(self.path,timeout=10)) as c:
            c.execute('PRAGMA foreign_keys=ON')
            with c: yield c
    def put(self,c,obj):
        raw=registry.canonical(obj); require(len(raw)<=MAX_BLOB,'object too large'); key=registry.digest(raw)
        old=c.execute('SELECT payload FROM objects WHERE id=?',(key,)).fetchone()
        if old: require(old[0]==raw,'object integrity failure')
        else: c.execute('INSERT INTO objects VALUES (?,?)',(key,raw))
        return key
    def get(self,c,key):
        row=c.execute('SELECT payload FROM objects WHERE id=?',(key,)).fetchone()
        require(row is not None and registry.digest(row[0])==key,'missing or altered object')
        x=registry.load(row[0]); require(registry.canonical(x)==row[0],'noncanonical object'); return x
    def state(self,c,key):
        s=self.get(c,key); row=c.execute('SELECT parent FROM states WHERE id=?',(key,)).fetchone()
        require(row is not None and s.get('schema')==VERSION and row[0]==s['parent'],'state linkage failure'); return s
    def save_state(self,c,s):
        key=self.put(c,s); c.execute('INSERT OR IGNORE INTO states VALUES (?,?)',(key,s['parent'])); self.state(c,key); return key
    def init(self,budget=100):
        require(type(budget) is int and 1<=budget<=100000,'invalid budget')
        s={'schema':VERSION,'parent':None,'tick':0,'budget_total':budget,'budget_spent':0,'entities':{},'results':[],'terril':[],'imports':[],'material_balances':{},'physical_validations':0}
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); key=self.save_state(c,s); old=c.execute('SELECT head FROM branches WHERE name=?',('main',)).fetchone()
            if old:
                current=self.state(c,old[0]); require(current['budget_total']==budget,'existing world budget differs'); return old[0]
            c.execute('INSERT INTO branches VALUES (?,?)',('main',key)); return key
    def head(self,branch='main'):
        with self.conn() as c:
            row=c.execute('SELECT head FROM branches WHERE name=?',(branch_name(branch),)).fetchone(); require(row is not None,'branch missing'); return row[0],self.state(c,row[0])
    def inspect(self,key):
        with self.conn() as c: return self.get(c,key)
    def fork(self,name,at):
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); self.state(c,at); old=c.execute('SELECT head FROM branches WHERE name=?',(branch_name(name),)).fetchone()
            if old: require(old[0]==at,'branch already exists at another state')
            else: c.execute('INSERT INTO branches VALUES (?,?)',(name,at))
        return at
    def commit(self,c,branch,expected,s):
        old=self.state(c,expected); require(s['parent']==expected and s['tick']==old['tick']+1,'invalid transition'); key=self.save_state(c,s)
        require(c.execute('UPDATE branches SET head=? WHERE name=? AND head=?',(key,branch_name(branch),expected)).rowcount==1,'stale branch head'); return key
    def import_morphology(self,branch,expected,path,mesh_path,obj_path):
        path=Path(path); require(path.stat().st_size<=MAX_BLOB,'report too large'); raw=path.read_bytes(); report=registry.load(raw); rid=sha(report)
        require(path.stem==rid and raw==registry.canonical(report) and report.get('schema')=='morphogenesis.v1' and report['physical_validations']==0,'morphology report integrity')
        mp=Path(mesh_path); op=Path(obj_path); require(max(mp.stat().st_size,op.stat().st_size)<=MAX_BLOB,'artifact size'); mesh=registry.load(mp.read_bytes()); require(sha(mesh)==report['mesh_sha256'] and registry.digest(op.read_bytes())==report['obj_sha256'],'geometry artifact integrity')
        require(mesh['edge_manifold_closed']==report['mesh_closed_edge_check'],'mesh status mismatch')
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            row=c.execute('SELECT head FROM branches WHERE name=?',(branch_name(branch),)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if rid in s['imports']: return expected
            self.put(c,report); self.put(c,mesh)
            # OBJ bytes are ASCII text; retain as an object, with original file digest.
            oid=self.put(c,{'schema':'nidus.obj.v1','original_sha256':report['obj_sha256'],'text':op.read_bytes().decode('ascii')})
            entity={'kind':'geometry_population','report':rid,'mesh':report['mesh_sha256'],'obj':oid,'candidate_count':len(report['search']['candidates']),'selected_id':report['search']['selected_id'],'mesh_closed_edge_check':report['mesh_closed_edge_check'],'physical_validation':False}
            eid=self.put(c,entity); s['entities'][rid]=eid; s['imports'].append(rid)
            for r in report['terril']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':r}))
            s['parent']=expected; s['tick']+=1; return self.commit(c,branch,expected,s)
    def run(self,branch,expected,jobs,workers=2):
        require(type(workers) is int and 1<=workers<=MAX_WORKERS and isinstance(jobs,list) and 1<=len(jobs)<=MAX_JOBS,'batch limit')
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch_name(branch),)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            prior={self.get(c,r)['job_id']:r for r in s['results']}; pending={}; reports={}
            for j in jobs:
                models.keys(j,'model parameters'); model=j['model']; require(isinstance(model,str),'invalid model'); p=models.validate(model,j['parameters']); key=sha(j)
                if model=='morphology.regrade.v1':
                    require(p['report'] in s['imports'],'report not imported'); reports[p['report']]=self.get(c,p['report'])
                if key not in prior: pending[key]=j
            cost=sum(models.CATALOG[j['model']]['cost_units'] for j in pending.values()); require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        if not pending: return {'head':expected,'new_results':0,'reused':len(jobs),'cost_units':0}
        def task(pair):
            jid,j=pair; model=j['model']; p=j['parameters']; result={'schema':'nidus.experiment.v1','job_id':jid,'job':j,'model_spec':models.CATALOG[model],'environment':models.environment(),'physical_validation':False}
            try:
                if model=='morphology.regrade.v1':
                    with tempfile.TemporaryDirectory() as t:
                        path=Path(t)/(p['report']+'.json'); path.write_bytes(registry.canonical(reports[p['report']])); data=models.execute(model,p,path)
                else: data=models.execute(model,p)
                result.update({'status':'MODEL_CHECK_PASSED' if data['check_passed'] else 'MODEL_DISCREPANCY','data':data}); registry.canonical(result)
            except Exception as exc:
                result.pop('data',None); result.update({'status':'EXECUTION_FAILED','error_type':type(exc).__name__,'error':str(exc)[:500]})
            return result
        start=time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool: results=list(pool.map(task,sorted(pending.items())))
        elapsed=time.perf_counter()-start
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); current=self.state(c,expected); require(current==s,'state changed')
            for result in results:
                rid=self.put(c,result); s['results'].append(rid)
                if result['status']!='MODEL_CHECK_PASSED': s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':{'kind':result['status'],'next':'inspect model and input'}}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'new_results':len(results),'reused':len(jobs)-len(results),'cost_units':cost,'wall_seconds':elapsed,'workers':workers}
    def transfer(self,branch,expected,material,initial,flows):
        # OIKOS: toy conserved integer quantities in grams, not physical manufacturing.
        require(isinstance(material,str) and 1<=len(material)<=80 and isinstance(initial,dict) and 1<=len(initial)<=32 and isinstance(flows,list) and len(flows)<=64,'invalid material ledger')
        require(all(isinstance(k,str) and 1<=len(k)<=80 and type(v) is int and 0<=v<=10**12 for k,v in initial.items()),'invalid balances')
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected); old=s['material_balances'].get(material); require(old is None or old==initial,'initial balances mismatch'); balances=dict(initial)
            for f in flows:
                models.keys(f,'source destination grams'); a,b,n=f['source'],f['destination'],f['grams']; require(isinstance(a,str) and isinstance(b,str) and a in balances and b in balances and a!=b and type(n) is int and 0<n<=balances[a],'invalid transfer'); balances[a]-=n; balances[b]+=n
            require(sum(initial.values())==sum(balances.values()),'conservation error'); s['material_balances'][material]=balances; receipt=self.put(c,{'schema':'nidus.flow.v1','material':material,'initial':initial,'flows':flows,'final':balances}); s['entities']['flow:'+receipt]=receipt; s['parent']=expected; s['tick']+=1; return self.commit(c,branch,expected,s)
    def verify(self):
        with self.conn() as c:
            keys=[x[0] for x in c.execute('SELECT id FROM objects')]; states=[x[0] for x in c.execute('SELECT id FROM states')]; branches=dict(c.execute('SELECT name,head FROM branches'))
            for k in keys: self.get(c,k)
            for k in states:
                s=self.state(c,k); require(0<=s['budget_spent']<=s['budget_total'] and s['physical_validations']==0,'state invariant'); require(s['tick']==0 if s['parent'] is None else s['tick']==self.state(c,s['parent'])['tick']+1,'tick mismatch')
                for ref in list(s['entities'].values())+s['results']+s['terril']+s['imports']: self.get(c,ref)
                for ref in s['results']:
                    r=self.get(c,ref); require(r.get('schema')=='nidus.experiment.v1' and r['job_id']==sha(r['job']) and r['physical_validation'] is False,'result linkage failure')
                for ref in s['terril']:
                    r=self.get(c,ref); require(r.get('schema')=='nidus.residue.v1','residue schema'); self.get(c,r['source'])
                for ref in s['entities'].values():
                    e=self.get(c,ref)
                    if e.get('kind')=='geometry_population':
                        for k2 in ('report','mesh','obj'): self.get(c,e[k2])
            for name,head in branches.items(): branch_name(name); self.state(c,head)
            require(not c.execute('PRAGMA foreign_key_check').fetchall(),'foreign key failure')
            return {'objects':len(keys),'states':len(states),'branches':branches,'integrity':'PASS'}
