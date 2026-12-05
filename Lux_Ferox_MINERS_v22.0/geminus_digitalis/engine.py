"""Fixed insulated cell graphs; temperatures are excess above a reference.
No physical asset, live telemetry, arbitrary topology input or external execution.
"""
from fractions import Fraction as F
from morphodynamica.engine import edges

STEPS=8
TRAIN=('path','ring')
HOLDOUT=('grid','three_rows','grid_2x3','ring_12')
PROFILES=('gradient','uniform','alternating')

def geometry(name):
    if name in ('path','ring','grid','three_rows'): return 9,edges(name)
    if name=='grid_2x3': return 6,[(i,i+1) for i in range(6) if i%3!=2]+[(i,i+3) for i in range(3)]
    if name=='ring_12': return 12,[(i,(i+1)%12) for i in range(12)]
    raise ValueError('unknown fixed geometry')

def initial(n,profile):
    if profile=='gradient': return tuple(F(8*i,n-1) for i in range(n))
    if profile=='uniform': return (F(4),)*n
    if profile=='alternating': return tuple(F(8*(i%2)) for i in range(n))
    raise ValueError('unknown profile')

def lap(v,links):
    out=[F(0)]*len(v)
    for i,j in links:
        d=v[i]-v[j];out[i]+=d;out[j]-=d
    return tuple(out)

def reference(v,links):
    for _ in range(STEPS): v=tuple(x-y/8 for x,y in zip(v,lap(v,links)))
    return v

def basis(v,links):
    terms=[v]
    for _ in range(3): terms.append(lap(terms[-1],links))
    return terms

def fit():
    # Fix constant coefficient to 1: the polynomial preserves total energy.
    gram=[[F(0)]*4 for _ in range(3)]
    for name in TRAIN:
        n,links=geometry(name)
        for profile in PROFILES:
            v=initial(n,profile); b=basis(v,links); y=reference(v,links)
            for i in range(n):
                x=[b[j][i] for j in (1,2,3)]; target=y[i]-v[i]
                for j in range(3):
                    for k in range(3): gram[j][k]+=x[j]*x[k]
                    gram[j][3]+=x[j]*target
    for j in range(3):
        pivot=next(k for k in range(j,3) if gram[k][j]);gram[j],gram[pivot]=gram[pivot],gram[j]
        d=gram[j][j];gram[j]=[x/d for x in gram[j]]
        for k in range(3):
            if k!=j:
                d=gram[k][j];gram[k]=[x-d*y for x,y in zip(gram[k],gram[j])]
    return (F(1),*(row[3] for row in gram))

def predict(v,links,coeff):
    b=basis(v,links)
    return tuple(sum(c*t[i] for c,t in zip(coeff,b)) for i in range(len(v)))

def run():
    c=fit()
    return {'schema':'geminus.fixed.v1','scope':'synthetic insulated thermal graphs, 1 J/K per cell, 1 s step, 0.125 W/K per edge, fixed 8 steps','training_geometries':list(TRAIN),'heldout_geometries':list(HOLDOUT),'profiles':list(PROFILES),'coefficient_exact':[str(x) for x in c],'coefficient_float':[float(x) for x in c],'training_cases':len(TRAIN)*len(PROFILES),'physical_validation':False,'live_twin':False}
