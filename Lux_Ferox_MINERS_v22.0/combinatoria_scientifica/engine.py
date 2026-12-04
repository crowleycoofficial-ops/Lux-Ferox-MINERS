"""Exact bounded Krylov relations for the inherited passive thermal fixtures."""
from fractions import Fraction as F
from experimentum_crucis import engine as exp
from certitudo_numerica import engine as c
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from emergentia_scientifica import engine as prev

HISTORICAL=tuple((name,p) for name in c.CATALOG+exp.NEW for p in g.PROFILES)
NEW=tuple((name,p) for name in ('ring_8','grid_4x4') for p in ('impulse','mixed','irregular'))
CASES=HISTORICAL+NEW

def specimen(name,p):
    if (name,p) not in CASES:raise ValueError('outside fixed corpus')
    n,e=exp.geometry(name)
    if p in g.PROFILES:v=g.initial(n,p)
    elif p=='impulse':v=(F(8),)+(F(0),)*(n-1)
    elif p=='mixed':v=tuple(F(4+2*(-1)**i+((i%4==0)-(i%4==2))) for i in range(n))
    else:v=tuple(F((i*i+3*i+1)%9) for i in range(n))
    return v,e

def center(v,e):
    means=list(v)
    for group in inv.components(len(v),e):
        mean=sum(v[i] for i in group)/len(group)
        for i in group:means[i]=mean
    return tuple(means),tuple(x-y for x,y in zip(v,means))

def relation(columns,target):
    """Solve independent-column linear system exactly; reject inconsistent or nonunique."""
    k=len(columns);n=len(target)
    if not 1<=k<=3 or any(len(x)!=n for x in columns):raise ValueError('bad dimensions')
    a=[[F(col[i]) for col in columns]+[F(target[i])] for i in range(n)]
    for j in range(k):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:return None
        a[j],a[pivot]=a[pivot],a[j];d=a[j][j];a[j]=[x/d for x in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                d=a[i][j];a[i]=[x-d*y for x,y in zip(a[i],a[j])]
    x=tuple(a[j][-1] for j in range(k))
    if any(sum(col[i]*q for col,q in zip(columns,x))!=target[i] for i in range(n)):return None
    return x

def discover(name,p):
    v,e=specimen(name,p);mu,w=center(v,e);l=g.lap(v,e)
    mode=prev.mode(v,e,l)
    if mode is not None:return {'kind':'component_mode','applications':1,'v':v,'e':e,'mu':mu,'basis':(w,l),'mode':mode}
    powers=[w,l]
    for k in (2,3):
        powers.append(g.lap(powers[-1],e));a=relation(powers[:k],powers[k])
        if a is not None:return {'kind':'krylov','applications':k,'v':v,'e':e,'mu':mu,'basis':tuple(powers),'relation':a}
    return {'kind':'reference_prefix','applications':3,'v':v,'e':e,'mu':mu,'basis':tuple(powers)}

def run():
    rows=[]
    for n,p in CASES:
        d=discover(n,p);rows.append({'geometry':n,'profile':p,'kind':d['kind'],'discovery_applications':d['applications'],'relation':list(map(str,d.get('relation',()))),'eigenvalues':d.get('mode',(None,[]))[1]})
    return {'schema':'combinatoria.fixed.v1','cases':rows,'scope':'42 fixed thermal fixtures; exact relation L^k w=sum a_j L^j w, k<=3; component mode retained','physical_validation':False}
