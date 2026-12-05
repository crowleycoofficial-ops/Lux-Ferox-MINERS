"""Finite binary toy beliefs. No human profiles or neural calibration."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
N=8
PATHS=tuple(product((0,1),repeat=N))
RULES=('STATIC','ANCHOR_LOW','ASYM_LOW','ASYM_HIGH','HAZARD_1_8','MEMORYLESS')
REGIMES={'stable_low':(0,)*N,'stable_high':(1,)*N}
for cut in (2,4,6):
    REGIMES[f'up_{cut}']=(0,)*cut+(1,)*(N-cut)
    REGIMES[f'down_{cut}']=(1,)*cut+(0,)*(N-cut)

def update(p,b,rule):
    if rule not in RULES or b not in (0,1) or not 0<p<1:raise ValueError('invalid finite toy update')
    # odds multiplier, symmetric for the calibrated observation model
    factor=F(3) if b else F(1,3)
    if rule=='ASYM_LOW' and not b:factor=F(1,9)
    if rule=='ASYM_HIGH' and b:factor=F(9)
    return factor*p/(1-p+factor*p)

@lru_cache(maxsize=None)
def trajectory(bits,rule):
    if rule not in RULES or len(bits)!=N or any(b not in (0,1) for b in bits):raise ValueError('invalid finite trajectory')
    h={'HAZARD_1_8':F(1,8),'MEMORYLESS':F(1,2)}.get(rule,F(0))
    p=F(1,10) if rule=='ANCHOR_LOW' else F(1,2);out=[]
    for i,b in enumerate(bits):
        if i:p=h+(1-2*h)*p
        pre=p;p=update(p,b,rule);out.append((pre,p))
    return tuple(out)

@lru_cache(maxsize=None)
def weights(regime):
    if len(regime)!=N or any(z not in (0,1) for z in regime):raise ValueError('invalid regime')
    out=tuple(F(3**sum(b==z for b,z in zip(bits,regime)),4**N) for bits in PATHS)
    assert sum(out)==1
    return out

def accuracy(p,z):
    return F(1,2) if p==F(1,2) else F(int((p>F(1,2))==bool(z)))

def metrics(regime,rule):
    acc=pred_brier=state_brier=final=F(0);per=[F(0)]*N
    for bits,w in zip(PATHS,weights(regime)):
        t=trajectory(bits,rule)
        for i,((pre,post),z,b) in enumerate(zip(t,regime,bits)):
            a=w*accuracy(post,z);acc+=a;per[i]+=a
            pred_brier+=w*(F(1,4)+pre/2-b)**2
            state_brier+=w*(post-z)**2
        final+=w*(t[-1][1]-regime[-1])**2
    return {'state_accuracy':str(acc/N),'predictive_brier':str(pred_brier/N),'state_brier':str(state_brier/N),'final_state_brier':str(final),'per_step_accuracy':[str(x) for x in per]}

def run():
    rows={k:{rule:metrics(z,rule) for rule in RULES[:4]} for k,z in REGIMES.items()}
    # The mirror controls are exact, including ties credited at half.
    mirror=all(rows[k]['ASYM_LOW']['state_accuracy']==rows[('stable_high' if k=='stable_low' else 'stable_low' if k=='stable_high' else k.replace('up_','down_') if k.startswith('up_') else k.replace('down_','up_'))]['ASYM_HIGH']['state_accuracy'] for k in REGIMES)
    return {'schema':'ego139.v1','rows':rows,'mirror_accuracy_exact':mirror,'path_evaluations':len(REGIMES)*4*len(PATHS),'human_calibration':False}
