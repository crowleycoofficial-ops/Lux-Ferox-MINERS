"""Fixed graph partition representation audit, not a general discovery engine."""
from collections import defaultdict
from fractions import Fraction as F

MODELS=('global','cross_total','cross_profile')
def signature(c,model):
    n=c['n'];h=n//2;edges=c['edges'];degree=[sum(i in e for e in edges) for i in range(n)]
    cross=[sum(i in e and e[0]//h!=e[1]//h for e in edges) for i in range(n)]
    if model=='global':return (n,len(edges),tuple(sorted(degree)),c['features']['connected'])
    if model=='cross_total':return (n,sum(cross)//2)
    if model=='cross_profile':return (n,*sorted((tuple(sorted(cross[:h])),tuple(sorted(cross[h:])))))
    raise ValueError('unknown representation')

def groups(cases,model):
    out=defaultdict(list)
    for c in cases:out[signature(c,model)].append(c)
    return out

def run(old,new):
    rows=[]
    for model in MODELS:
        train=groups(old,model);both=groups(old+new,model);test=groups(new,model)
        stats=lambda g:{'signatures':len(g),'mixed_signatures':sum(len({c['commutes'] for c in v})>1 for v in g.values()),'mixed_cases':sum(len(v) for v in g.values() if len({c['commutes'] for c in v})>1),'minimum_errors':sum(min(sum(c['commutes'] for c in v),sum(not c['commutes'] for c in v)) for v in g.values())}
        pred=[]
        for c in new:
            vals={x['commutes'] for x in train.get(signature(c,model),[])}
            p=next(iter(vals)) if len(vals)==1 else None
            pred.append({'id':c['id'],'prediction':p,'actual':c['commutes'],'reason':'unseen' if not vals else ('ambiguous' if len(vals)>1 else 'historical_unanimity')})
        rows.append({'model':model,'historical':stats(train),'extension':stats(test),'combined':stats(both),'heldout':{'correct':sum(x['prediction'] is not None and x['prediction']==x['actual'] for x in pred),'wrong':sum(x['prediction'] is not None and x['prediction']!=x['actual'] for x in pred),'abstain':sum(x['prediction'] is None for x in pred),'rows':pred}})
    return {'schema':'paradigma.fixed.v1','models':rows,'scope':'historical lookup is not a proof; signatures preserve only selected observables'}
