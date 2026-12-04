"""Fixed ordering heuristics based only on structural features, not outcome labels."""
from random import Random
from heterodoxia.engine import corpus
PROFILES=('random','classicus','mad_scientist','transversalis','falsificator')
SEEDS=tuple(range(24));BUDGET=8

def order(n,profile,seed):
    if profile not in PROFILES:raise ValueError('unknown fixed profile')
    items=list(corpus(n));Random(seed).shuffle(items)
    if profile=='random':return items
    if profile=='classicus':return sorted(items,key=lambda c:(not c['features']['regular'],not c['features']['connected']))
    if profile=='mad_scientist':return sorted(items,key=lambda c:(-abs(2*c['features']['edges']-n*(n-1)//2),-c['features']['spread']))
    if profile=='falsificator':return sorted(items,key=lambda c:-c['features']['degree_variance_numerator'])
    # Round-robin feature strata, chosen before seeing any defect.
    strata={}
    for c in items:
        f=c['features'];strata.setdefault((f['edges'],f['connected'],f['regular']),[]).append(c)
    out=[]
    while strata:
        for k in list(strata):
            out.append(strata[k].pop(0))
            if not strata[k]:del strata[k]
    return out

def run():
    panels=[{'n':n,'profile':p,'seed':s,'ids':[c['id'] for c in order(n,p,s)[:BUDGET]]} for n in (4,6) for p in PROFILES for s in SEEDS]
    return {'schema':'divergentia_cognitiva.fixed.v1','budget_per_panel':BUDGET,'seeds':list(SEEDS),'panels':panels,'scope':'fixed graph corpus and static orderings, no LLM or autonomous search'}
