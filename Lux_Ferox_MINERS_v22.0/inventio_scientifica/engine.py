"""Lot 205: finite hypothesis gaps, deterministic discrimination, no discovery claims."""
from itertools import combinations
from designatio_experimenti.engine import HYPOTHESES, EXPERIMENTS, predict, metrics

def gaps(hs, resources, available=tuple(EXPERIMENTS), used=()):
    hs=tuple(hs); available=tuple(available); used=tuple(used); resources=tuple(resources)
    if len(set(hs))!=len(hs) or not set(hs)<=set(HYPOTHESES): raise ValueError('unknown or duplicate hypothesis')
    if len(resources)!=3 or any(type(x) is not int or x<0 for x in resources): raise ValueError('invalid resources')
    for items in (available,used):
        if len(set(items))!=len(items) or not set(items)<=set(EXPERIMENTS): raise ValueError('invalid experiments')
    rows=[]
    for e,(_,c,t,w) in EXPERIMENTS.items():
        if e in used or len(hs)<2: continue
        m=metrics(e,hs)
        if m['worst_remaining']==len(hs): continue
        deficit=[max(0,x-y) for x,y in zip((c,t,w),resources)]
        rows.append(dict(experiment=e,worst_remaining=m['worst_remaining'],separated_pairs=m['separated_pairs'],deficit=deficit,missing_capability=e not in available,feasible=not any(deficit) and e in available))
    feasible=[r for r in rows if r['feasible']]
    selected=min(feasible,key=lambda r:(r['worst_remaining'],-r['separated_pairs'],*EXPERIMENTS[r['experiment']][1:],r['experiment']),default=None)
    unresolved=[list(p) for p in combinations(hs,2) if all(predict(p[0],e)==predict(p[1],e) for e in EXPERIMENTS if e not in used)]
    return dict(hypotheses=list(hs),resources=list(resources),experiments=rows,selected=selected['experiment'] if selected else None,structurally_indistinguishable=unresolved,status='model_inconsistent' if not hs else 'identified_in_model' if len(hs)==1 else 'selected' if selected else 'no_informative_feasible_experiment')

def catalog():
    return [{'id':h,'predictions_m3h':{e:str(predict(h,e)) for e in EXPERIMENTS},'status':'synthetic_hypothesis','falsifier':'independent observation outside the predeclared prediction bound'} for h in HYPOTHESES]
