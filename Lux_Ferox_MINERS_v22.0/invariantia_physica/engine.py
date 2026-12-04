"""Fixed synthetic passive thermal graphs; exact rational arithmetic."""
from fractions import Fraction as F
from geminus_digitalis import engine as g
NEW=('path_6','grid_4x4')
CATALOG=g.TRAIN+g.HOLDOUT+NEW

def geometry(name):
    if name=='path_6': return 6,[(i,i+1) for i in range(5)]
    if name=='grid_4x4': return 16,[(i,i+1) for i in range(16) if i%4!=3]+[(i,i+4) for i in range(12)]
    return g.geometry(name)

def degree(n,links):
    d=[0]*n
    for i,j in links:d[i]+=1;d[j]+=1
    return max(d)

def components(n,links):
    adj=[set() for _ in range(n)]
    for i,j in links:adj[i].add(j);adj[j].add(i)
    unseen=set(range(n));out=[]
    while unseen:
        todo=[min(unseen)];group=set()
        while todo:
            i=todo.pop()
            if i in group:continue
            group.add(i);todo.extend(adj[i]-group)
        unseen-=group;out.append(sorted(group))
    return out

def checks(v,y,links):
    return {'energy_exact':sum(v)==sum(y),'component_energy_exact':all(sum(v[i] for i in c)==sum(y[i] for i in c) for c in components(len(v),links)), 'range_preserved':min(y)>=min(v) and max(y)<=max(v), 'component_range_preserved':all(min(v[i] for i in c)<=y[j]<=max(v[i] for i in c) for c in components(len(v),links) for j in c), 'variance_nonincreasing':sum(t*t for t in y)<=sum(t*t for t in v)}

def step(v,links,h):return tuple(x-h*y for x,y in zip(v,g.lap(v,links)))

def constrained(v,links):
    if degree(len(v),links)>4:raise ValueError('degree exceeds fixed passive domain')
    for _ in range(4):v=step(v,links,F(1,4))
    return v

def run():
    c=g.fit(); rows=[]
    for name in CATALOG:
        n,e=geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);old=g.predict(v,e,c);new=constrained(v,e)
            rows.append({'geometry':name,'profile':p,'degree':degree(n,e),'legacy':checks(v,old,e),'constrained':checks(v,new,e)})
    return {'schema':'invariantia.fixed.v1','scope':'fixed insulated equal-capacity graphs, maximum degree 4, synthetic only','cases':rows,'proof':'I-L/4 is symmetric nonnegative and doubly stochastic for maximum degree <=4; its fourth power preserves component sums, component bounds and does not increase squared norm by Jensen inequality.','all_constrained_invariants':all(all(r['constrained'].values()) for r in rows),'legacy_violation_cases':sum(not all(r['legacy'].values()) for r in rows),'physical_validation':False}
