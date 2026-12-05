"""Independent exact reference and bounded certificate checks, fixed synthetic corpus."""
from collections import Counter
from fractions import Fraction as F
from math import comb
from combinatoria_scientifica import engine as c
from transformatio import engine as t
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from emergentia_scientifica import engine as old
import statistics,time

def verify_relation(d):
    if d['kind']!='krylov':return False
    b=d['basis'];a=d['relation'];k=len(a)
    return len(b)==k+1 and all(g.lap(b[j],d['e'])==b[j+1] for j in range(k)) and all(sum(x[i]*q for x,q in zip(b,a))==b[-1][i] for i in range(len(d['v'])))

def independent_remainder(a):
    p=[F(comb(8,j)*(-1)**j,8**j) for j in range(9)];k=len(a)
    for j in range(8,k-1,-1):
        for i in range(k):p[j-k+i]+=p[j]*a[i]
        p[j]=F(0)
    return tuple(p[:k])

def run():
    rows=[]
    for n,p in c.CASES:
        d=c.discover(n,p);v,e=d['v'],d['e'];y,ops,q=t.reconstruct(d);ref=g.reference(v,e)
        exact=y==ref;cert=None
        if d['kind']=='krylov':cert=verify_relation(d) and q==independent_remainder(d['relation'])
        assert exact and cert is not False and all(inv.checks(v,y,e).values())
        prior=old.solve(n,p) if (n,p) in c.HISTORICAL else None
        rows.append({'geometry':n,'profile':p,'partition':'historical' if prior else 'new','kind':d['kind'],'applications':ops,'exact':exact,'certificate':cert,'prior_applications':prior[1] if prior else None,'prior_error':str(max(abs(a-b) for a,b in zip(prior[0],ref))) if prior else None,'invariants':True})
    return {'schema':'demonstratio.fixed.v1','cases':rows,'methods':dict(Counter(r['kind'] for r in rows)),'applications':sum(r['applications'] for r in rows),'historical_applications':sum(r['applications'] for r in rows if r['partition']=='historical'),'prior_applications':sum(r['prior_applications'] or 0 for r in rows),'reference_applications':8*len(rows),'exact':len(rows),'residues':[{'kind':'LOW_RANK_NOT_UNIVERSAL','cases':[[r['geometry'],r['profile']] for r in rows if r['kind']=='reference_prefix']},{'kind':'PHYSICAL_VALIDATION_ABSENT'}],'physical_validation':False}

def timing():
    def baseline():return [g.reference(*c.specimen(n,p)) for n,p in c.HISTORICAL]
    methods={'reference':baseline,'lot102':lambda:[old.solve(n,p)[0] for n,p in c.HISTORICAL],'lot105':lambda:[t.solve(n,p)[0] for n,p in c.HISTORICAL]}
    assert methods['reference']()==methods['lot105']()
    samples={k:[] for k in methods}
    for i in range(7):
        for k in (list(methods) if i%2==0 else list(reversed(methods))):
            f=methods[k];f();a=time.process_time_ns();b=time.perf_counter_ns()
            for _ in range(5):f()
            samples[k].append({'cpu_ms':(time.process_time_ns()-a)/5e6,'wall_ms':(time.perf_counter_ns()-b)/5e6})
    return {'scope':'36 historical cases; rational arithmetic, geometry and recognition included; no persistence or independent verification','samples':samples,'medians':{k:{m:statistics.median(r[m] for r in v) for m in v[0]} for k,v in samples.items()}}
