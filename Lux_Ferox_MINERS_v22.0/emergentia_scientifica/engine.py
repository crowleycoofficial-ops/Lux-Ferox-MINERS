"""Exact eigenmode deduction on a fixed passive thermal corpus; no external execution."""
from fractions import Fraction as F
from collections import Counter
from experimentum_crucis import engine as exp
from certitudo_numerica import engine as c
from invariantia_physica import engine as inv
from geminus_digitalis import engine as g

def mode(v,e,l):
    y=list(v);coeff=[]
    for group in inv.components(len(v),e):
        mean=sum(v[i] for i in group)/len(group);w={i:v[i]-mean for i in group}
        pivot=next((i for i in group if w[i]),None)
        lam=F(0) if pivot is None else l[pivot]/w[pivot]
        if any(l[i]!=lam*w[i] for i in group):return None
        coeff.append(str(lam))
        for i in group:y[i]=mean+(1-lam/8)**8*w[i]
    return tuple(y),coeff

def solve(name,p):
    n,e=exp.geometry(name);v=g.initial(n,p);l=g.lap(v,e)
    candidate=mode(v,e,l)
    if candidate is not None:return candidate[0],1,'exact_mode',F(0),candidate[1]
    ll=g.lap(l,e);d=inv.degree(n,e)
    for m in c.RESOLUTIONS:
        if m>=d:
            b=F(8-m,16*m)*max(map(abs,ll))
            if b<=c.TOL:return c.solve(m,v,e,(l,ll)),m,'telescopic',b,[]
    raise AssertionError('reference must qualify')

def run():
    rows=[]
    for name in c.CATALOG+exp.NEW:
        n,e=exp.geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);ref=g.reference(v,e);prev,old,_=exp.cheap(name,p);y,m,k,b,lam=solve(name,p)
            err=max(abs(x-z) for x,z in zip(y,ref))
            assert err<=b<=c.TOL and all(inv.checks(v,y,e).values())
            rows.append({'geometry':name,'profile':p,'method':k,'applications':m,'prior_applications':old,'error_exact':str(err),'bound_exact':str(b),'eigenvalues':lam,'prior_output_equal':y==prev,'invariants':True})
    return {'schema':'emergentia.fixed.v1','deduction':'D-102','cases':rows,'methods':dict(Counter(r['method'] for r in rows)),'applications':sum(r['applications'] for r in rows),'prior_applications':sum(r['prior_applications'] for r in rows),'reference_applications':8*len(rows),'qualified':len(rows),'max_error_exact':str(max(F(r['error_exact']) for r in rows)),'residues':[{'kind':'SINGLE_MODE_NOT_UNIVERSAL','cases':[[r['geometry'],r['profile']] for r in rows if r['method']=='telescopic']},{'kind':'PHYSICAL_VALIDATION_ABSENT'}],'physical_validation':False}
