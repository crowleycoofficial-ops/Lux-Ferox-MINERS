"""Compare fixed hypotheses on synthetic passive thermal graphs; no live data."""
from fractions import Fraction as F
import statistics,time
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from certitudo_numerica import engine as c
from resolutio_multiscala import engine as res
NEW=('path_7','ring_8')

def geometry(name):
    if name=='path_7':return 7,[(i,i+1) for i in range(6)]
    if name=='ring_8':return 8,[(i,(i+1)%8) for i in range(8)]
    return c.geometry(name)

def cheap(name,p):
    n,e=geometry(name);v=g.initial(n,p);l=g.lap(v,e);ll=g.lap(l,e);d=inv.degree(n,e)
    for m in c.RESOLUTIONS:
        if m>=d:
            b=F(8-m,16*m)*max(map(abs,ll))
            if b<=c.TOL:return c.solve(m,v,e,(l,ll)),m,b
    raise AssertionError('reference must qualify')

def run():
    coef=g.fit();rows=[]
    for name in c.CATALOG+NEW:
        n,e=geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);ref=g.reference(v,e);a=g.predict(v,e,coef);b=inv.constrained(v,e);y,m,bound=cheap(name,p)
            err=lambda z:max(abs(i-j) for i,j in zip(z,ref))
            assert err(y)<=bound<=c.TOL
            rows.append({'geometry':name,'profile':p,'partition':'new' if name in NEW else 'historical','legacy_error_exact':str(err(a)),'constrained_error_exact':str(err(b)),'hybrid_error_exact':str(err(y)),'legacy_energy':sum(a)==sum(v),'legacy_invariants':all(inv.checks(v,a,e).values()),'constrained_invariants':all(inv.checks(v,b,e).values()),'hybrid_invariants':all(inv.checks(v,y,e).values()),'steps':m,'bound_exact':str(bound),'prior_same':None if name in NEW else (y,m)==res.select(name,p)[:2]})
    def witnesses(model,property):return [[r['geometry'],r['profile']] for r in rows if r[property] and F(r[model+'_error_exact'])>c.TOL]
    hy=witnesses('legacy','legacy_energy');hi=witnesses('constrained','constrained_invariants')
    return {'schema':'experimentum.fixed.v1','cases':rows,'hypotheses':[{'id':'H1','statement':'Global energy conservation suffices for accuracy <= 0.25 K','status':'REFUTED' if hy else 'NOT_REFUTED','witnesses':hy},{'id':'H2','statement':'Five invariants suffice for accuracy <= 0.25 K','status':'REFUTED' if hi else 'NOT_REFUTED','witnesses':hi},{'id':'H3','statement':'Telescopic-only selection equals multi-bound selection on historical corpus','status':'MATCHED_ON_CORPUS' if all(r['prior_same'] for r in rows if r['partition']=='historical') else 'DIFFERENT'}],'qualified':sum(F(r['hybrid_error_exact'])<=c.TOL for r in rows),'applications':sum(r['steps'] for r in rows),'reference_applications':8*len(rows),'max_error_exact':str(max(F(r['hybrid_error_exact']) for r in rows)),'residues':[{'kind':'ENERGY_NOT_ACCURACY','cases':hy},{'kind':'INVARIANTS_NOT_ACCURACY','cases':hi},{'kind':'CORPUS_MATCH_NOT_UNIVERSAL','note':'Equality of two selectors is observed only on the historical corpus.'},{'kind':'PHYSICAL_VALIDATION_ABSENT'}],'physical_validation':False}

def timing():
    items=[(n,p) for n in c.CATALOG for p in g.PROFILES]
    def baseline():
        out=[]
        for n,p in items:
            k,e=geometry(n);out.append(g.reference(g.initial(k,p),e))
        return out
    methods={'reference':baseline,'multi_bound_warm':lambda:[res.select(n,p)[0] for n,p in items],'telescopic_only':lambda:[cheap(n,p)[0] for n,p in items]}
    assert methods['multi_bound_warm']()==methods['telescopic_only']()
    samples={k:[] for k in methods}
    for i in range(7):
        for k in (list(methods) if i%2==0 else list(reversed(methods))):
            fn=methods[k];fn();t=time.process_time_ns();w=time.perf_counter_ns()
            for _ in range(3):fn()
            samples[k].append({'cpu_ms':(time.process_time_ns()-t)/3e6,'wall_ms':(time.perf_counter_ns()-w)/3e6})
    return {'scope':'30 historical cases, rational arithmetic, warm constants; setup/decision included; no persistence or external verification','samples':samples,'medians':{k:{m:statistics.median(r[m] for r in v) for m in v[0]} for k,v in samples.items()}}
