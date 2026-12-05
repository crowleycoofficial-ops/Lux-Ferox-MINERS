"""Lot 200: finite-horizon nonpreemptive list schedule with station replicas."""
from collections import Counter
from orchestratio_officinarum.engine import STATIONS,build
from scalabilitas_fabrilis.engine import CONCEPT, ROUTES, series, count
BASE={s:1 for s in STATIONS if s!='precision_station'}

def workload(standard,efficient):
    ops=[]
    for r,n in [('standard',standard),('efficient',efficient)]:
        s=series(r,n); p=ROUTES[r]
        if n: ops.append(dict(id=r+':setup',station=p['equipment'],minutes=s['setup_min'],deps=[]))
        for i in range(n):
            job=build(f'{r}-{i:03}',CONCEPT,p)
            for o in job:
                if o['id'].endswith(':housing'): o['deps'].append(r+':setup')
            ops.extend(job)
    return ops

def schedule(ops,capacity):
    if any(k not in STATIONS or type(v) is not int or v<0 for k,v in capacity.items()): raise ValueError('invalid capacity')
    rem={o['id']:o for o in ops}; done={}; busy={s:[0]*capacity.get(s,0) for s in STATIONS}
    if len(rem)!=len(ops): raise ValueError('duplicate task')
    for o in ops:
        if o['station'] not in STATIONS or type(o['minutes']) is not int or o['minutes']<=0 or not set(o['deps'])<=rem.keys(): raise ValueError('invalid task')
    todo=set(rem)
    while todo:
        ready={i for i in todo if not set(rem[i]['deps'])&todo}
        if not ready: raise ValueError('cycle')
        todo-=ready
    missing=sorted({o['station'] for o in ops if not busy[o['station']]})
    if missing: return dict(status='missing_station',missing=missing,duration_min=None,timeline=[])
    while rem:
        options=[]
        for o in rem.values():
            if not set(o['deps'])<=done.keys(): continue
            for i,t in enumerate(busy[o['station']]):
                start=max([t]+[done[d]['end'] for d in o['deps']]); options.append((start,o['id'],i))
        start,oid,i=min(options); o=rem.pop(oid); end=start+o['minutes']; busy[o['station']][i]=end; done[oid]={**o,'machine':i,'start':start,'end':end}
    return dict(status='scheduled',missing=[],duration_min=max((o['end'] for o in done.values()),default=0),timeline=list(done.values()))

def evaluate(a,b,capacity,horizon,raw_limit,energy_limit,extra_ops=()):
    for v in (a,b,horizon,raw_limit,energy_limit): count(v)
    rows=[series('standard',a),series('efficient',b)]
    totals={k:sum(r[k] for r in rows) for k in ('units','raw_g','net_g','residue_g','energy_wh','cost_cents')}
    ops=workload(a,b)+list(extra_ops); w=Counter()
    for o in ops: w[o['station']]+=o['minutes']
    timeline=schedule(ops,capacity); reasons=[]
    if totals['raw_g']>raw_limit: reasons.append('raw')
    if totals['energy_wh']>energy_limit: reasons.append('energy')
    if timeline['status']!='scheduled': reasons.append('station')
    elif timeline['duration_min']>horizon: reasons.append('deadline')
    # Station workload is a necessary lower bound, not an achievable schedule.
    lower=max(((v+capacity[s]-1)//capacity[s] for s,v in w.items() if capacity.get(s,0)),default=0)
    return dict(standard=a,efficient=b,**totals,workload=dict(w),workload_lower_bound_min=lower,schedule=timeline,admissible=not reasons,reasons=reasons)

def choose(demand,capacity,horizon,raw_limit,energy_limit,extra_ops=()):
    count(demand)
    rows=[evaluate(a,b,capacity,horizon,raw_limit,energy_limit,extra_ops) for a in range(demand+1) for b in range(demand-a+1)]
    good=[r for r in rows if r['admissible']]
    best=min(good,key=lambda r:(-r['units'],r['cost_cents'],r['energy_wh'],r['raw_g'],r['schedule']['duration_min'],r['standard'])) if good else None
    return dict(best=best,evaluated=len(rows))
