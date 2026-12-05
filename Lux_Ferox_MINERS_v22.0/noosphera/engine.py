"""Bounded comparative scheduling experiment for civil insulation calculations.
No external agents, arbitrary jobs, code execution, network or equipment control.
"""
import random
from biosphera.engine import BioWorld
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys, execute
from synapse.engine import freeze

MODEL='noosphera.panel_coordination.v1'
POLICIES=('central','random','stigmergic','stigmergic_claim')
SPEC={'model':MODEL,'scope':'fixed synthetic civil panel study; logical workers, synchronous rounds',
      'cost':'one nominal slot per proposal including collision; not CPU or energy',
      'trace':'integer intensity; 85% retained per round, capped at 1000; prerequisite success raises child signal by 120; persistent evidence separate',
      'execution':'local closed thermal model; at most one solve per task per run; no physical validation'}

def catalog():
    tasks=[]
    for top in ('series','parallel'):
        for f in (.25,.5,.75):
            for thickness in (.1,.15):
                base=f'{top}-{int(f*100)}-{int(thickness*1000)}'
                for level,cells in [('coarse',4),('fine',8)]:
                    tasks.append({'id':base+'-'+level,'niche':top,'level':level,
                                  'parent':None if level=='coarse' else base+'-coarse',
                                  'weight':1 if level=='coarse' else 2,
                                  'params':{'width':1.,'thickness':thickness,'fraction':f,'k1':.1,'k2':.25,'cells':cells,'topology':top}})
    return sorted(tasks,key=lambda x:x['id'])

def validate(p):
    keys(p,'policy seed budget rounds workers')
    require(p['policy'] in POLICIES,'invalid policy')
    for k,lo,hi in [('seed',0,2**32-1),('budget',1,128),('rounds',1,48),('workers',1,8)]:
        require(type(p[k]) is int and lo<=p[k]<=hi,'invalid '+k)
    return freeze(p)

def run(parameters):
    p=validate(parameters); rng=random.Random(p['seed']); tasks={t['id']:t for t in catalog()}
    intensity={k:100*t['weight'] for k,t in tasks.items()}; done={}; observations={}; history=[]; spent=collisions=0
    for step in range(1,p['rounds']+1):
        ready=[k for k,t in tasks.items() if k not in observations and (t['parent'] is None or t['parent'] in done)]
        if not ready or spent==p['budget']: break
        snapshot=dict(intensity); proposals=[]
        for worker in range(min(p['workers'],p['budget']-spent)):
            if p['policy']=='central':
                available=[k for k in ready if k not in proposals]
                if not available: break
                # Globally informed baseline; coarse work also unlocks one fine task.
                rank=lambda k: tasks[k]['weight']+(1 if tasks[k]['level']=='coarse' else 0)
                best=max(map(rank,available)); chosen=rng.choice([k for k in available if rank(k)==best])
            elif p['policy']=='random': chosen=rng.choice(ready)
            else:
                # Identical signal snapshot; no direct messages. Claim variant also sees
                # prior local claims in this simulated round; no real distributed CAS.
                niche=('series','parallel','general')[worker%3]
                local=ready if p['policy']=='stigmergic' else [k for k in ready if k not in proposals]
                if not local: break
                if rng.randrange(5)==0: chosen=rng.choice(local)
                else:
                    weights=[max(10,snapshot[k])*(2 if tasks[k]['niche']==niche else 1) for k in local]
                    chosen=rng.choices(local,weights=weights,k=1)[0]
            proposals.append(chosen)
        spent+=len(proposals); unique=list(dict.fromkeys(proposals)); collisions+=len(proposals)-len(unique)
        for k in intensity: intensity[k]=intensity[k]*85//100
        for k in unique:
            t=tasks[k]; raw=execute('thermal.panel.v1',t['params']); obs=raw['observables']; parent=t['parent']
            delta=abs(obs['conductance']-done[parent]['observables']['conductance']) if parent else None
            passed=raw['check_passed'] and (delta is None or delta<=1e-8*max(1,abs(obs['conductance'])))
            observation={'task':k,'model':'thermal.panel.v1','parameters':t['params'],'parent':parent,'observables':obs,'mesh_delta':delta,'check_passed':bool(passed),'physical_validation':False}
            observations[k]=observation
            if passed:
                done[k]=observation
                for child in tasks:
                    if tasks[child]['parent']==k: intensity[child]=min(1000,intensity[child]+120)
            intensity[k]=0
        history.append({'round':step,'ready':ready,'snapshot':snapshot,'proposals':proposals,'executed':unique,'collisions':len(proposals)-len(unique),'spent':spent,'intensity_after':dict(intensity)})
    residues=[{'kind':'unresolved_task' if k not in observations else 'numerical_divergence','task':k,'parent':t['parent'],'next':'retain for a separate civil panel study'} for k,t in tasks.items() if k not in done]
    metrics={'resolved':len(done),'fine_resolved':sum(tasks[k]['level']=='fine' for k in done),'weighted_coverage':sum(tasks[k]['weight'] for k in done),'series_resolved':sum(tasks[k]['niche']=='series' for k in done),'parallel_resolved':sum(tasks[k]['niche']=='parallel' for k in done),'attempts':spent,'collisions':collisions,'solver_calls':len(observations),'failed_checks':len(observations)-len(done),'unresolved':len(residues),'physical_validations':0}
    require(spent==len(observations)+collisions and spent<=p['budget'],'proposal accounting')
    return freeze({'schema':'noosphera.report.v1','spec':SPEC,'parameters':p,'catalog_sha256':sha(catalog()),'observations':observations,'history':history,'metrics':metrics,'residues':residues})

def compare(parameters,seeds):
    p=validate(parameters); require(isinstance(seeds,list) and 1<=len(seeds)<=16 and all(type(s) is int and 0<=s<2**32 for s in seeds) and len(set(seeds))==len(seeds),'seed list')
    rows=[]
    for seed in seeds:
        for policy in POLICIES:
            r=run({**p,'seed':seed,'policy':policy}); rows.append({'seed':seed,'policy':policy,**r['metrics']})
    measures=('resolved','fine_resolved','weighted_coverage','collisions','attempts','solver_calls','series_resolved','parallel_resolved')
    return {'schema':'noosphera.comparison.v1','parameters':p,'seeds':seeds,'rows':rows,'mean':{policy:{k:sum(r[k] for r in rows if r['policy']==policy)/len(seeds) for k in measures} for policy in POLICIES},'scope':'paired seeds on one fixed task graph; descriptive only'}

class NooWorld(BioWorld):
    def run_noo(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='noosphera:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'noosphera replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+p['budget']<=s['budget_total'],'budget exceeded')
        report=run(p); cost=report['metrics']['attempts']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_noo(self):
        result=self.verify_bio(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('noosphera:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='noosphera:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'noosphera replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'noosphera residue missing')
                    ids.add(rid)
        return {**result,'noo_reports':len(ids),'noo_replay':'PASS'}
