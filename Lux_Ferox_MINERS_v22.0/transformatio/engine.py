"""Reduced polynomial evaluation on a certified finite invariant span."""
from fractions import Fraction as F
from math import comb
from combinatoria_scientifica import engine as c
from geminus_digitalis import engine as g

def remainder(a):
    # Multiply coordinates by I-L/8 eight times, reducing L^k with the relation.
    k=len(a)
    if k not in (2,3):raise ValueError('unsupported rank')
    x=[F(1)]+[F(0)]*(k-1)
    for _ in range(8):
        z=[x[j]-(x[j-1] if j else F(0))/8-x[-1]*a[j]/8 for j in range(k)];x=z
    return tuple(x)

def reconstruct(d):
    kind=d['kind'];v=d['v'];e=d['e'];b=d['basis'];m=d['mu']
    if kind=='component_mode':return d['mode'][0],1,()
    if kind=='krylov':
        q=remainder(d['relation']);return tuple(m[i]+sum(qj*bj[i] for qj,bj in zip(q,b)) for i in range(len(v))),d['applications'],q
    # Reuse the 3 already-computed powers to form A^3 v, then five remaining steps.
    y=tuple(m[i]+sum(F(comb(3,j)*(-1)**j,8**j)*b[j][i] for j in range(4)) for i in range(len(v)))
    for _ in range(5):y=tuple(x-z/8 for x,z in zip(y,g.lap(y,e)))
    return y,8,()

def solve(name,p):return reconstruct(c.discover(name,p))

def run():
    return {'schema':'transformatio.fixed.v1','cases':[{'geometry':n,'profile':p,'output':list(map(str,y)),'applications':ops,'reduced_coordinates':list(map(str,q))} for n,p in c.CASES for y,ops,q in [solve(n,p)]],'proof':'If L^k w=sum a_j L^j w, the span of w,...,L^(k-1)w is invariant under L. Multiplying by I-L/8 in this basis yields the exact discrete solution. If no relation is found, the binomial expansion of A^3 reuses the computed powers before completing five steps.','physical_validation':False}
