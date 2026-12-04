"""Exhaustive cost comparison on a fixed educational model, no acquisition."""
from observabilitas.engine import NAMES,TRUTH,UNIFORM
from identificatio.engine import readings,invert
from pertinentia.engine import subsets,metrics
COST=dict(zip(NAMES,(2,2,1,1,3,1,2,3)))

def cost(names):return sum(COST[n] for n in names)

def frontier(rows):
    return [r for r in rows if not any(s['cost']<=r['cost'] and s['signatures']>=r['signatures'] and (s['cost']<r['cost'] or s['signatures']>r['signatures']) for s in rows)]

def run():
    rows=[]
    for names in subsets():
        rows.append({**metrics(names),'cost':cost(names),'gradient_candidates':len(invert(readings(TRUTH,names))),'uniform_candidates':len(invert(readings(UNIFORM,names)))})
    f=frontier(rows);best=min(r['cost'] for r in rows if r['gradient_candidates']==1)
    maxsig=max(r['signatures'] for r in rows);globalcost=min(r['cost'] for r in rows if r['signatures']==maxsig)
    return {'schema':'parcimonia.report.v1','costs':COST,'cost_unit':'arbitrary additive nominal units, not measured resources','subsets':rows,'frontier':f,'minimum_gradient_cost':best,'minimum_gradient_sets':[r for r in rows if r['gradient_candidates']==1 and r['cost']==best],'maximum_signatures':maxsig,'minimum_max_signatures_cost':globalcost,'maximum_signature_sets':[r for r in rows if r['signatures']==maxsig and r['cost']==globalcost],'residues':[{'kind':'NOMINAL_COST_NOT_MEASURED_ENERGY'},{'kind':'UNIFORM_COUPLING_UNIDENTIFIABLE_AT_ANY_COST'}]}
