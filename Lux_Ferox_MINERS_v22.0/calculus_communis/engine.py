"""Fixed offline workload: shared normalized scalar recurrence, independent physical checks."""
from fractions import Fraction as F
import time,statistics,platform,math
from isomorphia.engine import DOMAINS, mapping
from memoria_computationalis.engine import Memory,key,MODES,METHODS,HS,STEPS
from nidus_ferox.engine import require,sha

def requests():
    maps=[mapping(n) for n in DOMAINS]
    return tuple((m['domain'],key(method,h,m['signature']),n,m['scale'],m['time_scale_s'],m['unit']) for method in METHODS for h in HS for n in STEPS for m in maps)

def batch(mode,req):
    mem=Memory(mode);out=[]
    for name,k,n,scale,ts,unit in req:
        val=mem.get(k,n)*scale
        out.append((name,k[2],str(k[3]),n,n*k[3]*ts,unit,val))
    return out,mem.stats()

def physical_reference(method,h,n,scale,ts):
    # Direct physical-coordinate steps using stage evaluations, not normalized factor.
    dt=h*ts;x=F(scale)
    for _ in range(n):
        a=-x/ts
        if method=='euler':x+=dt*a
        else:
            b=-(x+dt*a/2)/ts;c=-(x+dt*b/2)/ts;d=-(x+dt*c)/ts
            x+=dt*(a+2*b+2*c+d)/6
    return x

def run():
    req=requests();ref=[physical_reference(k[2],k[3],n,s,t) for _,k,n,s,t,_ in req];rows=[];base=None
    for mode in MODES:
        out,stats=batch(mode,req);require([x[-1] for x in out]==ref,'physical-coordinate mismatch')
        if base is None:base=out
        require(out==base,'cache changed outputs')
        rows.append({'mode':mode,**stats,'output_sha256':sha([list(map(str,x)) for x in out]),'exact_checks':len(ref)})
    errors={method:max(abs(float(v/s)-math.exp(-float(n*k[3]))) for (_,k,n,s,_,_),v in zip(req,ref) if k[2]==method) for method in METHODS}
    return {'schema':'calculus_communis.report.v1','comparisons':rows,'normalized_error_vs_continuous':errors,'outputs':[{'domain':x[0],'method':x[1],'h':x[2],'n':x[3],'time_s':str(x[4]),'unit':x[5],'value':str(x[6])} for x in base],'residues':[{'kind':'DISCRETIZATION_RETAINED','note':'Cache does not eliminate discretization error; Euler and RK4 keys are distinct.'},{'kind':'COST_SCOPE','note':'Runtime measured separately with prebuilt fixed keys, cold cache each batch. No physical validation, energy or whole-system speed claim.'}]}

def benchmark():
    req=requests();samples={m:[] for m in MODES}
    for m in MODES:batch(m,req)
    for rep in range(7):
        for j in range(len(MODES)):
            m=MODES[(j+rep)%len(MODES)];w=time.perf_counter_ns();c=time.process_time_ns()
            for _ in range(12):batch(m,req)
            samples[m].append({'cpu_ns_per_batch':(time.process_time_ns()-c)/12,'wall_ns_per_batch':(time.perf_counter_ns()-w)/12})
    return {'schema':'calculus_communis.timing.v1','python':platform.python_version(),'platform':platform.platform(),'requests_per_batch':len(req),'batches_per_sample':12,'samples_per_method':7,'results':[{'mode':m,'median_cpu_us':statistics.median(s['cpu_ns_per_batch'] for s in samples[m])/1000,'median_wall_us':statistics.median(s['wall_ns_per_batch'] for s in samples[m])/1000,'samples':samples[m]} for m in MODES]}
