"""Fixed synthetic normalized excess-temperature curves, no physical measurements."""
from fractions import Fraction as F
# (initial excess fraction, retention per time step); fixed ambient, passive modes.
CASES={
 'constant':((F(1),F(1)),),
 'mono_half':((F(1),F(1,2)),),
 'mono_three_quarters':((F(1),F(3,4)),),
 'mono_five_eighths':((F(1),F(5,8)),),
 'mixture_equal':((F(1,2),F(1,2)),(F(1,2),F(3,4))),
 'mixture_quarter':((F(1,4),F(1,2)),(F(3,4),F(3,4))),
 'mixture_other_rates':((F(2,5),F(1,4)),(F(3,5),F(7,8))),
 'mono_seven_eighths':((F(1),F(7,8)),),
}
METHODS=('HOLD','LINEAR','GEOMETRIC','TWO_MODES')
TIMES=tuple(range(6));FIT=(0,1);TEST=(2,3,4,5)
def reference(modes):return tuple(sum(a*r**t for a,r in modes) for t in TIMES)
def independent(modes):
    states=[a for a,r in modes];out=[]
    for t in TIMES:
        out.append(sum(states));states=[x*r for x,(a,r) in zip(states,modes)]
    return tuple(out)
def predict(method,y0,y1):
    if method=='HOLD':return tuple(y0 for t in TIMES)
    if method=='LINEAR':return tuple(y0+t*(y1-y0) for t in TIMES)
    if method=='GEOMETRIC':
        if y0<=0 or not 0<=y1<=y0:return None
        return tuple(y0*(y1/y0)**t for t in TIMES)
    if method=='TWO_MODES':
        a=3*y0-4*y1;b=y0-a
        if min(a,b)<0:return None
        return tuple(a*F(1,2)**t+b*F(3,4)**t for t in TIMES)
    raise ValueError('unknown method')
def run():
    rows={};groups={};crosschecks=0
    for name,modes in CASES.items():
        y=reference(modes);assert y==independent(modes);crosschecks+=len(y)
        models={}
        for method in METHODS:
            p=predict(method,*y[:2])
            if p is None:models[method]={'status':'OUTSIDE_DOMAIN'};continue
            err=[abs(p[t]-y[t]) for t in TEST]
            models[method]={'status':'EVALUATED','prediction':list(map(str,p)),'fit_exact':p[:2]==y[:2],'test_exact':not any(err),'mae':str(sum(err)/len(err)),'max_error':str(max(err)),'passive_bounds':all(0<=x<=y[0] for x in p) and all(a>=b for a,b in zip(p,p[1:]))}
        rows[name]={'reference':list(map(str,y)),'modes':[[str(a),str(r)] for a,r in modes],'models':models}
        groups.setdefault(tuple(map(str,y[:2])),[]).append(name)
    collisions=[{'observations':list(k),'cases':v,'distinct_futures':len({tuple(rows[n]['reference'][2:]) for n in v})} for k,v in groups.items() if len(v)>1]
    summary={}
    for m in METHODS:
        evaluated=[r['models'][m] for r in rows.values() if r['models'][m]['status']=='EVALUATED']
        summary[m]={'evaluated':len(evaluated),'abstentions':len(rows)-len(evaluated),'fit_exact':sum(r['fit_exact'] for r in evaluated),'test_exact':sum(r['test_exact'] for r in evaluated),'bounds_violations':sum(not r['passive_bounds'] for r in evaluated),'mean_mae_applicable':str(sum(F(r['mae']) for r in evaluated)/len(evaluated))}
    return {'schema':'critica.externa149.v1','rows':rows,'summary':summary,'collisions':collisions,'reference_crosschecks':crosschecks,'fit_times':list(FIT),'test_times':list(TEST),'physical_validation':False}
