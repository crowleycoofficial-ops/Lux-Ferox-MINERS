"""Fixed decorative panel packing constraints, no physical manufacturing model."""
from convergentia.engine import pairs,AREAS,solve
from nidus_ferox.engine import require
SUPPORTS=((12,12),(4,24),(3,12))

def fit(area,support):
    require(type(support) is tuple and support in SUPPORTS,'unsupported support')
    x,y=support
    eligible=[(w,h) for w,h in pairs(area) if (w<=x and h<=y) or (h<=x and w<=y)]
    best=min(eligible,key=lambda p:(sum(p),p)) if eligible else None
    baseline=solve(area)
    return {'area':area,'support':list(support),'feasible_count':len(eligible),'shape':list(best) if best else None,'perimeter':2*sum(best) if best else None,'same_as_unconstrained':list(best)==baseline['shape'] if best else False}

def run():
    rows=[fit(a,s) for s in SUPPORTS for a in AREAS]
    return {'schema':'affordantia.report.v1','synthetic':True,'rows':rows,'feasible':sum(r['shape'] is not None for r in rows),'changed':sum(r['shape'] is not None and not r['same_as_unconstrained'] for r in rows),'infeasible':sum(r['shape'] is None for r in rows),'residues':[{'kind':'SUPPORT_CONSTRAINT_CHANGES_SOLUTION','scope':'rectangular support constraints can change or exclude an optimum; no material validation'}]}
