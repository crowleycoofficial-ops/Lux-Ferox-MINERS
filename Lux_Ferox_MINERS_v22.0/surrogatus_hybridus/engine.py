"""Bounded hybrid comparison on fixed synthetic heat graphs only."""
from fractions import Fraction as F
import statistics,time
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from generalisatio.engine import TOL

def hybrid(name,profile):
    n,e=inv.geometry(name);v=g.initial(n,profile)
    if inv.degree(n,e)>4:raise ValueError('outside passive model')
    # Shared prefix: L v and L^2 v suffice to construct A^2 v or B^2 v.
    l=g.lap(v,e);ll=g.lap(l,e)
    bound=max(map(abs,ll))/16
    if bound<=TOL:
        y=tuple(x-a/2+b/16 for x,a,b in zip(v,l,ll))
        for _ in range(2):y=inv.step(y,e,F(1,4))
        return y,bound,'constrained',4
    y=tuple(x-a/4+b/64 for x,a,b in zip(v,l,ll))
    for _ in range(6):y=inv.step(y,e,F(1,8))
    return y,bound,'reference',8

def error(a,b):return max(abs(x-y) for x,y in zip(a,b))

def run():
    c=g.fit();rows=[]
    for name in inv.CATALOG:
        n,e=inv.geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);ref=g.reference(v,e);legacy=g.predict(v,e,c);new=inv.constrained(v,e);y,b,mode,ops=hybrid(name,p)
            en=error(new,ref);eh=error(y,ref);el=error(legacy,ref)
            assert en<=b and eh<=TOL and all(inv.checks(v,y,e).values())
            rows.append({'geometry':name,'profile':p,'partition':'new' if name in inv.NEW else ('prior_train' if name in g.TRAIN else 'prior_holdout'),'legacy_error_K':float(el),'constrained_error_K':float(en),'hybrid_error_K':float(eh),'legacy_qualified':el<=TOL,'constrained_qualified':en<=TOL,'hybrid_qualified':eh<=TOL,'bound_K_exact':str(b),'bound_K':float(b),'mode':mode,'operator_applications':ops,'reference_K':[str(x) for x in ref],'hybrid_K':[str(x) for x in y]})
    summary={}
    for part in ('all','prior_train','prior_holdout','new'):
        a=[r for r in rows if part=='all' or r['partition']==part];summary[part]={'cases':len(a),**{m:{'qualified':sum(r[m+'_qualified'] for r in a),'max_error_K':max(r[m+'_error_K'] for r in a)} for m in ('legacy','constrained','hybrid')},'hybrid_constrained':sum(r['mode']=='constrained' for r in a),'hybrid_applications':sum(r['operator_applications'] for r in a),'reference_applications':8*len(a)}
    residues=[{'kind':'SYNTHETIC_ONLY','note':'No physical asset, live telemetry or physical validation.'},{'kind':'CONSERVATIVE_BOUND','cases':[{'geometry':r['geometry'],'profile':r['profile']} for r in rows if r['constrained_qualified'] and r['mode']=='reference']},{'kind':'CONSTRAINED_ACCURACY_FAILURE','cases':[{'geometry':r['geometry'],'profile':r['profile'],'error_K':r['constrained_error_K']} for r in rows if not r['constrained_qualified']]},{'kind':'ENERGY_UNMEASURED','note':'Operator counts and local CPU time are not energy measurements.'}]
    return {'schema':'surrogatus.fixed.v1','cases':rows,'summary':summary,'tolerance_K':float(TOL),'bound_proof':'A=I-L/8, B=I-L/4, A^2-B=L^2/64. A^2 and B commute and are infinity-norm contractions. Telescoping their fourth powers gives ||A^8 v-B^4 v||inf <=4||L^2v||inf/64. Shared prefix costs two Laplacians; subsequent work costs 2 or 6 more.','residues':residues,'physical_validation':False}

def timing():
    # All 24 fixed cases; exact fractions. Geometry/profile setup included in all.
    items=[(n,p) for n in inv.CATALOG for p in g.PROFILES]; c=g.fit()
    def baseline(which):
        out=[]
        for name,p in items:
            n,e=inv.geometry(name);v=g.initial(n,p)
            out.append(g.reference(v,e) if which=='reference' else inv.constrained(v,e) if which=='constrained' else g.predict(v,e,c))
        return out
    methods={'reference':lambda:baseline('reference'),'constrained':lambda:baseline('constrained'),'legacy':lambda:baseline('legacy'),'hybrid':lambda:[hybrid(n,p)[0] for n,p in items]}
    rows=run()['cases']; assert methods['hybrid']()==[tuple(F(x) for x in r['hybrid_K']) for r in rows]
    samples={k:[] for k in methods}
    for rep in range(7):
        for k in (list(methods) if rep%2==0 else list(reversed(methods))):
            fn=methods[k];fn();t=time.process_time_ns();w=time.perf_counter_ns()
            for _ in range(3):fn()
            samples[k].append({'cpu_ms':(time.process_time_ns()-t)/3e6,'wall_ms':(time.perf_counter_ns()-w)/3e6})
    return {'scope':'24 fixed cases, rational arithmetic, setup and hybrid bound included; legacy fit precomputed; excludes external verification, persistence and energy','samples':samples,'medians':{k:{m:statistics.median(r[m] for r in v) for m in v[0]} for k,v in samples.items()}}
