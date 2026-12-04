"""Exact polynomial enclosure on fixed spectral intervals; no empirical extrapolation claim."""
from fractions import Fraction as F
from math import comb
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv

def residual(c):
    return tuple((c[i] if i<len(c) else F(0))-F(comb(8,i)*(-1)**i,8**i) for i in range(9))

def evaluate(c,z):return sum(a*z**i for i,a in enumerate(c))

def bernstein(c,a,b):
    # p(a+(b-a)t) = sum q_j t^j = sum beta_j B_{j,n}(t).
    n=len(c)-1
    q=[sum(c[k]*comb(k,j)*a**(k-j)*(b-a)**j for k in range(j,n+1)) for j in range(n+1)]
    return tuple(sum(q[j]*F(comb(k,j),comb(n,j)) for j in range(k+1)) for k in range(n+1))

def enclosure(c,hi):
    # Fixed 32 subintervals; convex hull property bounds the polynomial everywhere.
    if hi not in (2,4,6,8):raise ValueError('outside fixed spectral catalogue')
    p=residual(c); endpoints=[F(hi*i,32) for i in range(33)]
    upper=max(abs(x) for a,b in zip(endpoints,endpoints[1:]) for x in bernstein(p,a,b))
    lower=max(abs(evaluate(p,x)) for x in endpoints)
    return {'interval':[0,hi],'subintervals':32,'sample_lower_exact':str(lower),'upper_exact':str(upper),'sample_lower':float(lower),'upper':float(upper)}

def run():
    c=g.fit(); rows=[enclosure(c,h) for h in (2,4,6,8)]
    bounds={r['interval'][1]:F(r['upper_exact']) for r in rows};cases=[]
    for name in inv.CATALOG:
        n,e=inv.geometry(name); hi=2*inv.degree(n,e); u=bounds[hi]
        for p in g.PROFILES:
            v=g.initial(n,p); centered=tuple(x-sum(v)/n for x in v)
            bound_squared=u*u*sum(x*x for x in centered)
            err=max(abs(x-y) for x,y in zip(g.reference(v,e),g.predict(v,e,c)))
            assert err*err<=bound_squared
            cases.append({'geometry':name,'profile':p,'spectral_upper':hi,'error_bound_squared_K2':str(bound_squared),'certified_at_0_25K':bound_squared<=F(1,16),'actual_error_K':float(err)})
    return {'schema':'extrapolatio.fixed.v1','enclosures':rows,'cases':cases,'proof':'Symmetric L has spectrum in [0,2*dmax] by Gershgorin. Residual polynomial vanishes at zero, so max local error <= uniform spectral enclosure times Euclidean norm of mean-centered initial state. Bernstein convex hull bounds use rational arithmetic.','physical_validation':False}
