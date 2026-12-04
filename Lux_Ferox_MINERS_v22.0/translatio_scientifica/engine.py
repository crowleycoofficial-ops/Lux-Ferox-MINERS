"""Transfer of the lot 105 solver to three fixed domains; independent physical edge-flux reference."""
from fractions import Fraction as F
import statistics,time
from canonica import engine as c
from transformatio import engine as old
from nidus_ferox.engine import sha

def physical_history(s):
    x=s['x'];history=[x]
    for _ in range(s['steps']):
        delta=[F(0)]*len(x)
        for i,j in s['edges']:
            flux=s['coupling']*(x[i]-x[j])*s['dt']
            delta[i]-=flux;delta[j]+=flux
        x=tuple(v+q/s['capacity'] for v,q in zip(x,delta));history.append(x)
    return history

def shared():
    rows=[]
    for n,p in c.CASES:
        fixtures=[c.specimen(n,p,d) for d in c.DOMAINS]
        keys=[c.canonical(s) for s in fixtures]
        if any(k!=keys[0] for k in keys[1:]) or keys[0]['step']!='1/8':raise ValueError('incompatible fixture')
        y,ops,_=old.solve(n,p)
        rows.append((fixtures,[c.restore(s,y) for s in fixtures],ops))
    return rows

def run():
    rows=[]
    for fixtures,outputs,ops in shared():
        for s,y in zip(fixtures,outputs):
            ref=physical_history(s)[-1];assert y==ref
            rows.append({'geometry':s['geometry'],'profile':s['profile'],'domain':s['domain'],'canonical_id':sha(c.canonical(s)),'output':list(map(str,y)),'unit':s['unit'],'exact':True})
    return {'schema':'translatio.fixed.v1','cases':rows,'exact':len(rows),'shared_solves':len(c.CASES),'separate_solves':len(rows),'canonical_laplacian_applications':sum(ops for _,_,ops in shared()),'separate_physical_edge_sweeps':8*len(rows),'physical_validation':False}

def timing():
    def baseline():return [physical_history(c.specimen(n,p,d))[-1] for n,p in c.CASES for d in c.DOMAINS]
    def transfer():return [y for _,ys,_ in shared() for y in ys]
    assert baseline()==transfer();methods={'separate_reference':baseline,'shared_lot105':transfer};samples={k:[] for k in methods}
    for i in range(7):
        for k in (list(methods) if i%2==0 else list(reversed(methods))):
            fn=methods[k];fn();a=time.process_time_ns();b=time.perf_counter_ns()
            for _ in range(3):fn()
            samples[k].append({'cpu_ms':(time.process_time_ns()-a)/3e6,'wall_ms':(time.perf_counter_ns()-b)/3e6})
    return {'scope':'126 outputs; fixture construction and canonical comparisons included; independent reference retains all nine states; no persistence or independent checks in shared path','samples':samples,'medians':{k:{m:statistics.median(r[m] for r in v) for m in v[0]} for k,v in samples.items()}}
