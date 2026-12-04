"""Fixed evaluation and local timing; timing is not part of deterministic replay."""
from fractions import Fraction as F
import time,statistics
from geminus_digitalis import engine as g
from generalisatio import engine as gen

def run():
    report=gen.run(); rows=report['cases']; failures=[{'geometry':x['geometry'],'profile':x['profile'],'max_error_K':x['max_error_K']} for x in rows if not x['qualified']]
    residues=[{'kind':'SYNTHETIC_ONLY','note':'No physical twin or real telemetry.'},{'kind':'LIMITED_GENERALIZATION','note':'Only four held-out fixed topologies, same physical law and horizon.'},{'kind':'ENERGY_UNMEASURED','note':'No power or energy measurement.'}]
    if failures: residues.append({'kind':'SURROGATE_ERROR','cases':failures})
    violations=[{'geometry':x['geometry'],'profile':x['profile']} for x in rows if not x['range_preserved']]
    if violations: residues.append({'kind':'RANGE_VIOLATION','cases':violations})
    return {'schema':'deeptech.fixed.v1','all_energy_exact':all(F(x['energy_residual_J'])==0 for x in rows),'laplacian_applications':{'reference_per_case':8,'surrogate_per_case':3},'failure_count':len(failures),'residues':residues,'physical_validation':False}

def timing():
    # Same held-out cases, identical float64 input, precomputed matrices and coefficients.
    import numpy as np
    c=np.array([float(x) for x in g.fit()]); data=[]
    for name in g.HOLDOUT:
        n,e=g.geometry(name); L=np.zeros((n,n))
        for i,j in e: L[i,i]+=1;L[j,j]+=1;L[i,j]-=1;L[j,i]-=1
        M=np.eye(n)-L/8
        for p in g.PROFILES: data.append((L,M,np.array([float(x) for x in g.initial(n,p)])))
    def ref():
        out=[]
        for L,M,v in data:
            for _ in range(g.STEPS):v=M@v
            out.append(v)
        return out
    def surrogate():
        out=[]
        for L,M,v in data:
            y=c[3]*v
            # Horner form: c0*v + L*(c1*v + L*(c2*v + L*c3*v))
            for k in (2,1,0):y=c[k]*v+L@y
            out.append(y)
        return out
    # Verify both timed kernels against exact rational counterparts.
    rows=[x for x in gen.run()['cases'] if x['partition']=='heldout']; errors={}
    for name,fn,key in [('reference',ref,'reference_K'),('surrogate',surrogate,'prediction_K')]:
        errors[name]=max(float(np.max(np.abs(a-np.array([float(F(v)) for v in b[key]])))) for a,b in zip(fn(),rows))
        if errors[name]>1e-10:raise ValueError('timed kernel mismatch')
    methods={'reference':ref,'surrogate':surrogate}; results={k:[] for k in methods}
    for rep in range(7):
        for k in (list(methods) if rep%2==0 else list(reversed(methods))):
            fn=methods[k];fn(); t=time.process_time_ns();w=time.perf_counter_ns()
            for _ in range(100):fn()
            results[k].append({'cpu_us_per_batch':(time.process_time_ns()-t)/100000,'wall_us_per_batch':(time.perf_counter_ns()-w)/100000})
    return {'scope':'12 held-out cases, matrices and fit precomputed, no storage or verification in timing','repetitions':7,'batches_per_rep':100,'float_kernel_max_error_K':errors,'samples':results,'medians':{k:{m:statistics.median(x[m] for x in v) for m in v[0]} for k,v in results.items()}}
