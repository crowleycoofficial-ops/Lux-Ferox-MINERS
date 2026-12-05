"""Offline comparison of fixed graph-panel portfolios, equal unique-case budgets."""
from divergentia_cognitiva.engine import order, PROFILES, SEEDS
from heterodoxia.engine import corpus
BUDGETS=(4,8,12,16)
PORTFOLIOS={'polyphony':('mad_scientist','classicus','transversalis','falsificator'),
            'contrast':('mad_scientist','falsificator')}
STRATEGIES=PROFILES+tuple(PORTFOLIOS)

def panel(n,strategy,seed,budget):
    if n not in (4,6) or strategy not in STRATEGIES or seed not in SEEDS or budget not in BUDGETS:raise ValueError('fixed benchmark only')
    profiles=PORTFOLIOS.get(strategy,(strategy,));queues=[iter(order(n,p,seed)) for p in profiles]
    seen=set();selected=[];duplicates=0
    while len(selected)<budget:
        for p,q in zip(profiles,queues):
            for c in q:
                if c['id'] in seen:duplicates+=1;continue
                seen.add(c['id']);selected.append({'id':c['id'],'profile':p});break
            if len(selected)==budget:break
    return {'n':n,'strategy':strategy,'seed':seed,'budget':budget,'selected':selected,'duplicates_skipped':duplicates}

def run():
    return {'schema':'polyphonia.fixed.v1','budgets':list(BUDGETS),'strategies':list(STRATEGIES),'panels':[panel(n,p,s,b) for n in (4,6) for p in STRATEGIES for s in SEEDS for b in BUDGETS], 'scope':'fixed graph corpus, round-robin deduplication, no adaptive search'}
