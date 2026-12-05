"""Exact bounds for fixed passive equal-capacity thermal benchmark; no physical validation."""
from fractions import Fraction as F
from math import comb
from functools import lru_cache
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from extrapolatio.engine import bernstein

RESOLUTIONS=(2,4,8)
NEW=('path_5','grid_2x4')
CATALOG=inv.CATALOG+NEW
TOL=F(1,4)

def geometry(name):
    if name=='path_5':return 5,[(i,i+1) for i in range(4)]
    if name=='grid_2x4':return 8,[(i,i+1) for i in range(8) if i%4!=3]+[(i,i+4) for i in range(4)]
    return inv.geometry(name)

def residual(m):
    if m not in RESOLUTIONS:raise ValueError('unsupported resolution')
    return tuple(F(comb(8,k)*(-1)**k,8**k)-(F(comb(m,k)*(-1)**k,m**k) if k<=m else 0) for k in range(9))

@lru_cache(maxsize=12)
def constants(m,d):
    if m not in RESOLUTIONS or d not in (1,2,3,4) or d>m:raise ValueError('outside passive domain')
    r=residual(m); assert r[:2]==(0,0)
    pts=[F(2*d*i,32) for i in range(33)]
    def upper(p):return max(abs(x) for a,b in zip(pts,pts[1:]) for x in bernstein(p,a,b))
    return upper(r),upper(r[2:])

def bound_squares(m,v,e,ll):
    d=inv.degree(len(v),e)
    u,q=constants(m,d)
    t=F(8-m,16*m)*max(map(abs,ll))
    components=inv.components(len(v),e)
    centered=max(sum((v[i]-sum(v[j] for j in c)/len(c))**2 for i in c) for c in components)
    moment=max(sum(ll[i]**2 for i in c) for c in components)
    return {'telescopic':t*t,'spectral_centered':u*u*centered,'spectral_curvature':q*q*moment}

def solve(m,v,e,prefix=None):
    if m not in RESOLUTIONS or inv.degree(len(v),e)>m:raise ValueError('outside passive domain')
    if prefix is None:
        y=v;start=0
    else:
        l,ll=prefix;y=tuple(x-2*a/m+b/m**2 for x,a,b in zip(v,l,ll));start=2
    for _ in range(start,m):y=inv.step(y,e,F(1,m))
    return y

def run():
    rows=[]
    for name in CATALOG:
        n,e=geometry(name);d=inv.degree(n,e)
        for p in g.PROFILES:
            v=g.initial(n,p);l=g.lap(v,e);ll=g.lap(l,e);ref=g.reference(v,e)
            for m in RESOLUTIONS:
                if d>m:continue
                y=solve(m,v,e);err=max(abs(a-b) for a,b in zip(y,ref));b=bound_squares(m,v,e,ll)
                assert all(err**2<=z for z in b.values()) and all(inv.checks(v,y,e).values())
                rows.append({'geometry':name,'profile':p,'steps':m,'degree':d,'error_exact':str(err),'error_K':float(err),'bound_squared':{k:str(z) for k,z in b.items()},'qualified':err<=TOL,'certified':{k:z<=TOL*TOL for k,z in b.items()}})
    return {'schema':'certitudo.fixed.v1','cases':rows,'tolerance_K':float(TOL),'proof':'A=I-L/8, B=I-L/m, r=8/m. A^r-B=(L^2/64) sum_{j=0}^{r-2}(r-1-j)A^j. Telescoping m commuting contraction factors gives (8-m)/(16m)||L^2v||inf. On each component residual polynomial R vanishes at zero and R=z^2 Q. Bernstein bounds on [0,2d] times centered norm or curvature norm give independent squared 2-norm bounds, also bounding infinity error. All certification arithmetic is rational.','physical_validation':False}
