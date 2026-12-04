"""Exact local execution of fixed graph plans; no eval, generated code or remote execution."""
from fractions import Fraction as F
import time,statistics,platform
from graphus_computationalis.engine import build,metrics,REQUESTS,H,DOMAINS,MODES
from memoria_computationalis.engine import factor
from calculus_communis.engine import physical_reference
from calculus_veritas.engine import independent
from nidus_ferox.engine import require,sha

def prepare(mode):
    g=build(mode);metrics(g)
    plan=tuple((n['op'],F(n['value']) if n['op']=='const' else tuple(n['args'])) for n in g['nodes'])
    return plan,tuple(o['node'] for o in g['outputs'])

def execute(mode):
    return _execute(prepare(mode))

def _execute(prepared):
    plan,indices=prepared;values=[]
    for op,arg in plan:
        values.append(arg if op=='const' else values[arg[0]]*values[arg[1]])
    return tuple(values[i] for i in indices)

def power():
    # Alternative baseline: one exact exponentiation for each method and horizon.
    normalized={(m,n):factor(m,H)**n for m,n in dict.fromkeys((m,n) for m,n,_ in REQUESTS)}
    return tuple(normalized[m,n]*DOMAINS[d][0] for m,n,d in REQUESTS)

def run():
    direct,shared=(execute(m) for m in MODES); p=power()
    reference=tuple(physical_reference(m,H,n,DOMAINS[d][0],DOMAINS[d][1]) for m,n,d in REQUESTS)
    require(direct==shared==p==reference,'exact arithmetic divergence')
    rows=[{'method':m,'n':n,'domain':d,'time_s':str(n*H*DOMAINS[d][1]),'unit':DOMAINS[d][2],'value':str(v)} for (m,n,d),v in zip(REQUESTS,shared)]
    return {'schema':'compilatio.report.v1','outputs':rows,'output_sha256':sha(rows),'exact_physical_coordinate_checks':len(rows),'power_baseline_matches':True,'physical_validation':False}

def benchmark():
    plans={m:prepare(m) for m in MODES}
    jobs={'direct_warm':lambda:_execute(plans['direct']),'shared_warm':lambda:_execute(plans['shared']),'direct_cold':lambda:execute('direct'),'shared_cold':lambda:execute('shared'),'power':power}
    samples={k:[] for k in jobs};names=list(jobs)
    for f in jobs.values():f()
    for rep in range(7):
        for i in range(len(names)):
            name=names[(i+rep)%len(names)];f=jobs[name];w=time.perf_counter_ns();c=time.process_time_ns()
            for _ in range(8):f()
            samples[name].append({'cpu_us':(time.process_time_ns()-c)/8000,'wall_us':(time.perf_counter_ns()-w)/8000})
    return {'schema':'compilatio.timing.v1','python':platform.python_version(),'platform':platform.platform(),'repetitions':7,'batches_per_sample':8,'results':{k:{'median_cpu_us':statistics.median(s['cpu_us'] for s in v),'median_wall_us':statistics.median(s['wall_us'] for s in v),'samples':v} for k,v in samples.items()}}
