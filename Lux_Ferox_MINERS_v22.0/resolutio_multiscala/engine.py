"""Fixed temporal resolution comparison; bounds computed before selecting a solution."""
from fractions import Fraction as F
from math import sqrt
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from certitudo_numerica import engine as c
from surrogatus_hybridus.engine import hybrid

def select(name,p):
    n,e=c.geometry(name);v=g.initial(n,p);d=inv.degree(n,e)
    l=g.lap(v,e);ll=g.lap(l,e)
    for m in c.RESOLUTIONS:
        if m<d:continue
        b=c.bound_squares(m,v,e,ll);winner=min(b,key=b.get)
        if b[winner]<=c.TOL**2:
            return c.solve(m,v,e,(l,ll)),m,b,winner
    raise AssertionError('reference must qualify')

def run():
    rows=[]
    for name in c.CATALOG:
        n,e=c.geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);y,m,b,winner=select(name,p);ref=g.reference(v,e)
            err=max(abs(x-z) for x,z in zip(y,ref));assert err**2<=b[winner] and err<=c.TOL
            assert all(inv.checks(v,y,e).values())
            rows.append({'geometry':name,'profile':p,'partition':'new' if name in c.NEW else 'prior','steps':m,'bound_method':winner,'bound_K':sqrt(float(b[winner])),'error_K':float(err),'result_exact':[str(x) for x in y],'prior_hybrid_steps':hybrid(name,p)[3] if name not in c.NEW else None})
    return {'schema':'resolutio.fixed.v1','cases':rows,'applications':sum(r['steps'] for r in rows),'reference_applications':8*len(rows),'prior_applications':sum(r['steps'] for r in rows if r['partition']=='prior'),'prior_hybrid_applications':sum(r['prior_hybrid_steps'] or 0 for r in rows),'max_error_K':max(r['error_K'] for r in rows),'residues':[{'kind':'TEMPORAL_ONLY','note':'Fixed spatial graph; resolution is number of time steps, not mesh refinement.'},{'kind':'REFERENCE_DISCRETIZATION','note':'Bounds refer to eight-step discrete model, not continuous physics.'},{'kind':'REFERENCE_FALLBACK','cases':[[r['geometry'],r['profile']] for r in rows if r['steps']==8]},{'kind':'ENERGY_UNMEASURED','note':'Operator counts not energy or total computational cost.'}],'physical_validation':False}
