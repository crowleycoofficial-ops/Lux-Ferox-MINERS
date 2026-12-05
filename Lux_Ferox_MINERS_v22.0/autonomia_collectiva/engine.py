"""Bounded civil-insulation scheduling laboratory; no arbitrary jobs or external agents."""
from concurrent.futures import ThreadPoolExecutor
import random
from noosphera.engine import NooWorld,catalog
from nidus_ferox.engine import sha,branch_name
from nidus_ferox.models import keys,require,execute
from synapse.engine import freeze
MODEL='autonomia.panel_workcell.v1'
POLICIES=('central','fixed','fixed_aligned','adaptive')
# Nominal costs, not measured runtimes or hardware capabilities.
COSTS=({'series':1,'parallel':3},{'series':3,'parallel':1},{'series':2,'parallel':2},{'series':1,'parallel':2})
NICHES=('parallel','series','series','parallel') # deliberately mismatched initial preferences
SPEC={'scope':'fixed civil panel graph, simulated heterogeneous workcells, local closed solver', 'cost':'integer nominal units, fine adds one; no wall-time claim','reservation':'sequential deterministic local claims; solver batch runs on actual threads','adaptation':'per-worker per-niche mean observed nominal base cost; no code or model modification','quality':'independent analytical and coarse/fine numerical checks; no physical validation'}

def validate(p):
    keys(p,'policy seed budget rounds outage')
    require(p['policy'] in POLICIES,'policy')
    for k,lo,hi in [('seed',0,2**32-1),('budget',1,128),('rounds',1,24)]:
        require(type(p[k]) is int and lo<=p[k]<=hi,'invalid '+k)
    require(type(p['outage']) is bool,'outage'); return freeze(p)

def actual_cost(w,t): return COSTS[w][t['niche']]+int(t['level']=='fine')

def solve(t,parent):
    try:
        raw=execute('thermal.panel.v1',t['params']); obs=raw['observables']; delta=abs(obs['conductance']-parent['observables']['conductance']) if parent else None
        passed=bool(raw['check_passed'] and (delta is None or delta<=1e-8*max(1,abs(obs['conductance']))))
        return {'task':t['id'],'parameters':t['params'],'parent':t['parent'],'observables':obs,'mesh_delta':delta,'check_passed':passed,'status':'PASS' if passed else 'DIVERGENCE','physical_validation':False}
    except Exception as exc:
        return {'task':t['id'],'parameters':t['params'],'parent':t['parent'],'check_passed':False,'status':'EXECUTION_FAILED','error_type':type(exc).__name__,'physical_validation':False}

def run(parameters):
    p=validate(parameters); rng=random.Random(p['seed']); tasks={t['id']:t for t in catalog()}; signals={k:100*t['weight'] for k,t in tasks.items()}; seen={}; done={}; hist=[]; spent=0
    samples=[{'series':[],'parallel':[]} for _ in COSTS]; activity=[0]*4
    for step in range(1,p['rounds']+1):
        ready=[k for k,t in tasks.items() if k not in seen and (t['parent'] is None or t['parent'] in done)]
        if not ready or spent>=p['budget']: break
        active=[w for w in range(4) if not(p['outage'] and w==0 and 3<=step<=5)]
        rng.shuffle(active); available=set(ready); choices=[]; blocked=0; start=spent
        for w in active:
            local=sorted(available)
            if not local: break
            if p['policy']=='central':
                # Oracle baseline knows nominal costs; globally greedy per available workcell.
                rank=lambda k:(tasks[k]['weight']/actual_cost(w,tasks[k]),signals[k])
                best=max(map(rank,local)); chosen=rng.choice([k for k in local if rank(k)==best])
            elif p['policy'] in ('fixed','fixed_aligned'):
                preferred=NICHES[w] if p['policy']=='fixed' else min(COSTS[w],key=COSTS[w].get)
                rank=lambda k: (tasks[k]['niche']==preferred,signals[k])
                best=max(map(rank,local)); chosen=rng.choice([k for k in local if rank(k)==best])
            else:
                def score(k):
                    t=tasks[k]; sample=samples[w][t['niche']]; estimated=sum(sample)/len(sample) if sample else 2
                    # Bounded exploration of unobserved categories; same fixed physical tasks.
                    return (max(10,signals[k])+40*t['weight'])/(estimated+int(t['level']=='fine')) + (35 if not sample else 0)
                if rng.randrange(5)==0: chosen=rng.choice(local)
                else:
                    best=max(map(score,local)); chosen=rng.choice([k for k in local if score(k)==best])
            t=tasks[chosen]; cost=actual_cost(w,t)
            if spent+cost>p['budget']:
                blocked+=1; continue
            spent+=cost; available.remove(chosen); choices.append((w,chosen,cost))
        for k in signals: signals[k]=signals[k]*85//100
        # All dependencies refer to the prior round. Parallel numerical execution only.
        def work(item):
            w,k,cost=item; t=tasks[k]; return solve(t,done.get(t['parent']))
        with ThreadPoolExecutor(max_workers=4) as pool: observations=list(pool.map(work,choices))
        for (w,k,cost),obs in zip(choices,observations):
            seen[k]=obs; activity[w]+=1; t=tasks[k]; samples[w][t['niche']].append(cost-int(t['level']=='fine')); signals[k]=0
            if obs['check_passed']:
                done[k]=obs
                for child in tasks:
                    if tasks[child]['parent']==k: signals[child]=min(1000,signals[child]+120)
        hist.append({'round':step,'active':active,'ready':ready,'claims':[{'worker':w,'task':k,'cost':c} for w,k,c in choices],'budget_blocked':blocked,'spent':spent,'signals':dict(signals)})
        if not choices: break
    residues=[{'kind':'unresolved' if k not in seen else seen[k]['status'],'task':k,'parent':t['parent']} for k,t in tasks.items() if k not in done]
    metrics={'resolved':len(done),'fine_resolved':sum(tasks[k]['level']=='fine' for k in done),'weighted_coverage':sum(tasks[k]['weight'] for k in done),'spent':spent,'solver_calls':len(seen),'failed_checks':len(seen)-len(done),'unresolved':len(residues),'physical_validations':0,'workers_used':sum(x>0 for x in activity),'budget_blocked':sum(h['budget_blocked'] for h in hist),'peak_batch':max((len(h['claims']) for h in hist),default=0)}
    require(spent==sum(c['cost'] for h in hist for c in h['claims']) and spent<=p['budget'],'budget invariant'); require(len(seen)==sum(activity),'duplicate claim')
    return freeze({'schema':'autonomia.report.v1','spec':SPEC,'parameters':p,'catalog_sha256':sha(catalog()),'observations':seen,'history':hist,'cost_samples':samples,'activity':activity,'metrics':metrics,'residues':residues})

def compare(parameters,seeds):
    p=validate(parameters); require(isinstance(seeds,list) and 1<=len(seeds)<=16 and all(type(s) is int and 0<=s<2**32 for s in seeds) and len(set(seeds))==len(seeds),'seeds')
    rows=[{'policy':policy,'outage':outage,'seed':seed,**run({**p,'policy':policy,'seed':seed,'outage':outage})['metrics']} for outage in (False,True) for policy in POLICIES for seed in seeds]
    means=[]
    for outage in (False,True):
        for policy in POLICIES:
            a=[r for r in rows if r['policy']==policy and r['outage']==outage]; means.append({'policy':policy,'outage':outage,**{k:sum(r[k] for r in a)/len(a) for k in ('resolved','fine_resolved','weighted_coverage','spent','failed_checks')}})
    return {'schema':'autonomia.comparison.v1','parameters':p,'seeds':seeds,'rows':rows,'means':means,'scope':'descriptive paired seeds, one synthetic graph; no physical or distributed validation'}

class CollectivaWorld(NooWorld):
    def run_collectiva(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='autonomia:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'autonomia replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+p['budget']<=s['budget_total'],'budget exceeded')
        report=run(p); cost=report['metrics']['spent']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_collectiva(self):
        result=self.verify_noo(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('autonomia:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='autonomia:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'autonomia replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'autonomia residue missing')
                    ids.add(rid)
        return {**result,'collectiva_reports':len(ids),'collectiva_replay':'PASS'}
