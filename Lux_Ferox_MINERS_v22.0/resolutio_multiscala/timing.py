"""Local CPU and wall timings; no energy estimate or hardware claims."""
import json,time,statistics
from certitudo_numerica import engine as c
from geminus_digitalis import engine as g
from resolutio_multiscala.engine import select

def reference():
    out=[]
    for name in c.CATALOG:
        n,e=c.geometry(name)
        for p in g.PROFILES:out.append(g.reference(g.initial(n,p),e))
    return out

def selected():return [select(name,p)[0] for name in c.CATALOG for p in g.PROFILES]

def cold():
    c.constants.cache_clear()
    return selected()

def run():
    methods={'reference':reference,'selected_warm':selected,'selected_cold':cold};samples={k:[] for k in methods}
    for rep in range(7):
        for k in (list(methods) if rep%2==0 else list(reversed(methods))):
            fn=methods[k];fn();a=time.process_time_ns();b=time.perf_counter_ns()
            for _ in range(3):fn()
            samples[k].append({'cpu_ms':(time.process_time_ns()-a)/3e6,'wall_ms':(time.perf_counter_ns()-b)/3e6})
    return {'scope':'30 fixed cases; rational arithmetic; geometry and selection included; warm reuses Bernstein constants, cold clears cache on each batch; no replay, verification, persistence or energy','samples':samples,'medians':{k:{m:statistics.median(x[m] for x in v) for m in v[0]} for k,v in samples.items()}}
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
