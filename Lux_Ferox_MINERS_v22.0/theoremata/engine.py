"""Exact polynomial coefficient certificates and explicitly scoped mathematical lemmas."""
from fractions import Fraction as F
from math import comb
from certitudo_numerica import engine as c

def mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return tuple(out)

def power(a,n):
    out=(F(1),)
    for _ in range(n):out=mul(out,a)
    return out

def identity(m):
    if m not in (2,4):raise ValueError('fixed resolution required')
    r=8//m;a=(F(1),F(-1,8));b=(F(1),F(-1,m));p=power(a,r)
    lhs=tuple(x-(b[i] if i<len(b) else 0) for i,x in enumerate(p))
    terms=[power(a,j) for j in range(r-1)]
    rhs=(F(0),F(0))+tuple(sum(F(r-1-j,64)*t[k] for j,t in enumerate(terms) if k<len(t)) for k in range(r-1))
    return {'m':m,'lhs':[str(x) for x in lhs],'rhs':[str(x) for x in rhs],'verified':lhs==rhs}

def run():
    ids=[identity(m) for m in (2,4)]
    residuals=[]
    for m in c.RESOLUTIONS:
        a=power((F(1),F(-1,8)),8);b=power((F(1),F(-1,m)),m)
        q=tuple(x-(b[i] if i<len(b) else 0) for i,x in enumerate(a))
        residuals.append({'m':m,'coefficients':[str(x) for x in q],'verified':q==c.residual(m) and q[:2]==(0,0)})
    return {'schema':'theoremata.fixed.v1','identities':ids,'residuals':residuals,'lemmas':[{'id':'TH-01','statement':'I-L/m is nonnegative and doubly stochastic for an undirected unit-weight graph with max degree <=m.','argument':'Diagonal entries 1-d_i/m >=0, off-diagonal entries 1/m on edges, row sums 1, symmetry implies column sums 1.','status':'DERIVATION_TEXT'},{'id':'TH-02','statement':'Component sums and ranges are preserved, squared norm cannot increase.','argument':'Apply TH-01 on each component; convex combinations preserve ranges and Jensen gives squared norm contraction.','status':'DERIVATION_TEXT'},{'id':'TH-03','statement':'Infinity error <= (8-m)/(16m) times ||L^2 v||inf for m=2,4,8 with max degree <=m.','argument':'Use verified polynomial identity, commuting operators, telescoping m powers, infinity contraction, and sum of coefficients r(r-1)/2 with r=8/m. m=8 is equality.','status':'DERIVATION_TEXT'}],'formal_kernel_proof':False,'physical_validation':False}
