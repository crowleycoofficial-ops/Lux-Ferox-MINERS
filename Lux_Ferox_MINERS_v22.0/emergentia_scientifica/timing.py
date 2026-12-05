"""Local CPU/wall timing, excluded from deterministic replay."""
import json,statistics,time
from experimentum_crucis import engine as exp
from certitudo_numerica import engine as c
from geminus_digitalis import engine as g
from . import engine as e

def run():
    items=[(n,p) for n in c.CATALOG+exp.NEW for p in g.PROFILES]
    def baseline():
        out=[]
        for n,p in items:
            k,links=exp.geometry(n);out.append(g.reference(g.initial(k,p),links))
        return out
    methods={'reference':baseline,'lot99':lambda:[exp.cheap(n,p)[0] for n,p in items],'lot102':lambda:[e.solve(n,p)[0] for n,p in items]}
    samples={k:[] for k in methods}
    for i in range(7):
        for k in (list(methods) if i%2==0 else list(reversed(methods))):
            fn=methods[k];fn();t=time.process_time_ns();w=time.perf_counter_ns()
            for _ in range(5):fn()
            samples[k].append({'cpu_ms':(time.process_time_ns()-t)/5e6,'wall_ms':(time.perf_counter_ns()-w)/5e6})
    return {'scope':'36 fixed cases; rational arithmetic; geometry and decision included; no persistence or verification; CPU and wall time in ms per batch','samples':samples,'medians':{k:{m:statistics.median(r[m] for r in v) for m in v[0]} for k,v in samples.items()}}
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
