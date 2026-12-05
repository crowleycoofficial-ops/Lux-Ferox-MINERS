"""Comparable float kernels, identical output shape, fixed offline workloads."""
import time,statistics,platform
from fractions import Fraction as F
from synthesis.engine import CASES,PROFILES,STEPS
from fidelitas.engine import history,error
from transitio.engine import switch
from nidus_ferox.engine import require
METHODS=('local','modal','mean','switch_1K','switch_0_1K')
CONFIGS=tuple((c,p,float(g),float(a),float(x),float(y)) for c,(g,a) in CASES.items() for p,(x,y) in PROFILES.items())

def kernel(method,g,a,x,y):
    require(method in METHODS,'unknown fixed method');u=1-a;v=u-g*5/6;m=(2*x+3*y)/5;d=x-y;out=[]
    if method=='local':
        for _ in range(STEPS+1):
            out.append((x,y));q=g*(x-y);x,y=u*x-q/2,u*y+q/3
    elif method=='modal':
        for _ in range(STEPS+1):out.append((m+.6*d,m-.4*d));m*=u;d*=v
    elif method=='mean':
        for _ in range(STEPS+1):out.append((m,m));m*=u
    else:
        tol=1. if method=='switch_1K' else .1;active=True
        for _ in range(STEPS+1):
            if active and .6*abs(d)<=tol:active=False
            if active:out.append((m+.6*d,m-.4*d));d*=v
            else:out.append((m,m))
            m*=u
    return out

def run():
    rows=[]
    for method in METHODS:
        errors=[];implementation=[];mean_errors=[]
        for c,p,g,a,x,y in CONFIGS:
            out=kernel(method,g,a,x,y);ref=history(c,p,'local')
            expected=history(c,p,method) if method in ('local','modal','mean') else [tuple(map(F,pair)) for pair in switch(c,p,F(1) if method=='switch_1K' else F(1,10))['history']]
            errors.extend(error(a,tuple(map(float,b))) for a,b in zip(out,ref))
            implementation.extend(error(a,tuple(map(float,b))) for a,b in zip(out,expected))
            mean_errors.extend(abs(2*a[0]+3*a[1]-float(2*b[0]+3*b[1])) for a,b in zip(out,ref))
        require(max(implementation)<1e-12,'float kernel mismatch')
        rows.append({'method':method,'max_local_error_K':max(errors),'max_implementation_error_K':max(implementation),'max_energy_error_J':max(mean_errors),'output_pairs':len(CONFIGS)*(STEPS+1)})
    return {'schema':'oeconomia.report.v1','comparisons':rows,'residues':[{'kind':'TIMING_SCOPE','note':'Runtime is measured separately; deterministic replay excludes timing. No energy measurement or physical calibration.'}]}

def benchmark():
    # Fixed workload and rotating order, same output allocation and no I/O.
    def batch(method):
        return [kernel(method,g,a,x,y) for _,_,g,a,x,y in CONFIGS]
    for method in METHODS:batch(method)
    samples={m:[] for m in METHODS}
    for rep in range(11):
        for j in range(len(METHODS)):
            m=METHODS[(j+rep)%len(METHODS)];w=time.perf_counter_ns();c=time.process_time_ns()
            for _ in range(300):batch(m)
            cpu=time.process_time_ns()-c;wall=time.perf_counter_ns()-w
            samples[m].append({'cpu_ns_per_batch':cpu/300,'wall_ns_per_batch':wall/300})
    return {'schema':'oeconomia.timing.v1','python':platform.python_version(),'platform':platform.platform(),'batches_per_sample':300,'samples_per_method':11,'trajectories_per_batch':8,'results':[{'method':m,'median_cpu_us':statistics.median(s['cpu_ns_per_batch'] for s in samples[m])/1000,'median_wall_us':statistics.median(s['wall_ns_per_batch'] for s in samples[m])/1000,'samples':samples[m]} for m in METHODS]}
