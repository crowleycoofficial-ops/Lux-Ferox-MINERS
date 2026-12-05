"""Bounded offline arithmetic comparisons on the exact lot84 decay workload."""
from fractions import Fraction as F
import statistics,time,math
import numpy as np
from graphus_computationalis.engine import REQUESTS,H,DOMAINS
from memoria_computationalis.engine import factor
from compilatio_scientifica.engine import power
from nidus_ferox.engine import require

METHODS=('scalar64','numpy64','numpy32','fixed8','fixed16')
PAIRS=tuple(dict.fromkeys((m,n) for m,n,_ in REQUESTS))
FACTORS=tuple(factor(m,H) for m,n in PAIRS)
HORIZONS=tuple(n for m,n in PAIRS)
INDEX=tuple(PAIRS.index((m,n)) for m,n,d in REQUESTS)
SCALES=tuple(DOMAINS[d][0] for m,n,d in REQUESTS)
TOLERANCE=F(1,1000) # dimensionless relative to output scale


def evaluate(method):
    require(method in METHODS,'unknown fixed backend')
    if method=='scalar64':
        y=[]
        for f,n in zip(FACTORS,HORIZONS):
            v=1.0;f=float(f)
            for _ in range(n):v*=f
            y.append(v)
        return tuple(y[i]*s for i,s in zip(INDEX,SCALES))
    if method in ('numpy64','numpy32'):
        dtype=np.float64 if method=='numpy64' else np.float32
        f=np.asarray([float(x) for x in FACTORS],dtype=dtype)
        n=np.asarray(HORIZONS);v=np.ones(len(n),dtype=dtype)
        for k in range(max(HORIZONS)):v=np.where(k<n,v*f,v)
        return tuple(float(x) for x in v[list(INDEX)]*np.asarray(SCALES,dtype=dtype))
    bits=8 if method=='fixed8' else 16
    q=1<<bits;y=[]
    for f,n in zip(FACTORS,HORIZONS):
        coeff=round(f*q);v=q
        for _ in range(n):v=round(F(v*coeff,q))
        y.append(F(v,q))
    return tuple(y[i]*s for i,s in zip(INDEX,SCALES))


def run():
    reference=power();rows=[]
    for method in METHODS:
        vals=evaluate(method)
        errors=[abs(F(x)-r)/s for x,r,s in zip(vals,reference,SCALES)]
        rows.append({'method':method,'max_normalized_error':float(max(errors)),'mean_normalized_error':float(sum(errors)/len(errors)),'qualified_outputs':sum(e<=TOLERANCE for e in errors),'outputs':[{'domain':d,'method':m,'n':n,'unit':DOMAINS[d][2],'time_s':str(n*H*DOMAINS[d][1]),'value':str(F(v)),'exact_reference':str(r)} for (m,n,d),v,r in zip(REQUESTS,vals,reference)]})
    return {'schema':'computatio.heterogenea.fixed.v1','normalized_tolerance':str(TOLERANCE),'reference':'lot84 exact discrete power','results':rows,'outputs_per_method':len(reference),'physical_validation':False}


def benchmark():
    jobs={'exact_power':power,**{m:lambda m=m:evaluate(m) for m in METHODS}}
    samples={k:[] for k in jobs};names=list(jobs); repetitions=7;batches=30
    for f in jobs.values():f()
    for rep in range(repetitions):
        for i in range(len(names)):
            name=names[(i+rep)%len(names)];f=jobs[name];w=time.perf_counter_ns();c=time.process_time_ns()
            for _ in range(batches):f()
            samples[name].append({'cpu_us':(time.process_time_ns()-c)/batches/1000,'wall_us':(time.perf_counter_ns()-w)/batches/1000})
    return {'schema':'heterogenea.timing.v1','numpy':np.__version__,'repetitions':repetitions,'batches_per_sample':batches,'results':{k:{'median_cpu_us':statistics.median(s['cpu_us'] for s in v),'median_wall_us':statistics.median(s['wall_us'] for s in v),'samples':v} for k,v in samples.items()}}
