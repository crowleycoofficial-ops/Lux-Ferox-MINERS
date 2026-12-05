"""Additive NIDUS extension: no mutation of the inherited model registry."""
from concurrent.futures import ThreadPoolExecutor
from nidus_ferox.engine import World,sha,branch_name,MAX_JOBS,MAX_WORKERS
from nidus_ferox.models import keys,environment
from . import models
import registry

require=models.require

class PhysicalWorld(World):
    def run_physical(self,branch,expected,jobs,workers=2):
        require(type(workers) is int and 1<=workers<=MAX_WORKERS and isinstance(jobs,list) and 1<=len(jobs)<=MAX_JOBS,'batch limit')
        # Freeze caller inputs, including nested lists, before computing identities.
        jobs=registry.load(registry.canonical(jobs)); branch=branch_name(branch)
        with self.conn() as c:
            s=self.state(c,expected)
            row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            prior={self.get(c,r)['job_id'] for r in s['results']}; pending={}
            for j in jobs:
                keys(j,'model parameters'); models.validate(j['model'],j['parameters']); jid=sha(j)
                if jid not in prior: pending[jid]=j
            cost=sum(models.CATALOG[j['model']]['cost_units'] for j in pending.values())
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        if not pending: return {'head':expected,'new_results':0,'reused':len(jobs),'cost_units':0}
        def task(pair):
            jid,j=pair; model=j['model']; r={'schema':'nidus.experiment.v1','job_id':jid,'job':j,'model_spec':models.CATALOG[model],'environment':environment(),'physical_validation':False}
            try:
                d=models.execute(model,j['parameters']); r.update(data=d,status='MODEL_CHECK_PASSED' if d['check_passed'] else 'MODEL_DISCREPANCY'); registry.canonical(r)
            except Exception as e:
                r.pop('data',None); r.update(status='EXECUTION_FAILED',error_type=type(e).__name__,error=str(e)[:500])
            return r
        with ThreadPoolExecutor(max_workers=workers) as pool: results=list(pool.map(task,sorted(pending.items())))
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed')
            for r in results:
                rid=self.put(c,r); s['results'].append(rid)
                if r['status']!='MODEL_CHECK_PASSED': s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':{'kind':r['status'],'next':'inspect constitutive model, convergence or calibration holdout'}}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'new_results':len(results),'reused':len(jobs)-len(results),'cost_units':cost}
