"""Finite offline binary observation benchmark, not a model of human cognition."""
from fractions import Fraction as F
from functools import lru_cache
from ego_scientificum.engine import PATHS,REGIMES,accuracy,weights
H= (F(0),F(1,8),F(1,2))
RULES=('STATIC','WINDOW2','WINDOW4','HAZARD','MEMORYLESS','MIXTURE')

def update(p,b):
    q=F(1,4)+p/2
    return (3*p/4/q if b else p/4/(1-q)), (q if b else 1-q)

@lru_cache(maxsize=None)
def trace(bits,rule):
    if rule not in RULES or any(b not in (0,1) for b in bits):raise ValueError('invalid rule or bits')
    ps=[F(1,2)]*3; mass=[F(1,3)]*3;out=[]
    for i,b in enumerate(bits):
        if rule.startswith('WINDOW'):
            k=int(rule[-1]);p=F(1,2)
            for old in bits[max(0,i-k+1):i]:p,_=update(p,old)
            post,_=update(p,b)
        else:
            pre=[h+(1-2*h)*p if i else p for h,p in zip(H,ps)]
            updated=[update(p,b) for p in pre];ps=[x[0] for x in updated]
            if rule=='MIXTURE':
                p=sum(a*v for a,v in zip(mass,pre));m=[a*x[1] for a,x in zip(mass,updated)];s=sum(m);mass=[a/s for a in m];post=sum(a*v for a,v in zip(mass,ps))
            else:
                j={'STATIC':0,'HAZARD':1,'MEMORYLESS':2}[rule];p=pre[j];post=ps[j]
        out.append((p,post))
    return tuple(out)

@lru_cache(maxsize=None)
def scenario_weights(z,r):
    if r==F(3,4):return weights(z)
    return tuple(r**sum(a==b for a,b in zip(bits,z))*(1-r)**sum(a!=b for a,b in zip(bits,z)) for bits in PATHS)

SCENARIOS={k:(v,F(3,4)) for k,v in REGIMES.items()}
for r,name in [(F(1,2),'uninformative'),(F(9,10),'strong_signal')]:
    for z in (0,1):SCENARIOS[f'{name}_{z}']=((z,)*8,r)

def metrics(z,r,rule):
    acc=sb=pb=F(0)
    for bits,w in zip(PATHS,scenario_weights(z,r)):
        for (pre,post),state,b in zip(trace(bits,rule),z,bits):
            acc+=w*accuracy(post,state);sb+=w*(post-state)**2;pb+=w*(F(1,4)+pre/2-b)**2
    return {k:str(v/8) for k,v in [('accuracy',acc),('state_brier',sb),('predictive_brier',pb)]}

def run():
    rows={k:{rule:metrics(z,r,rule) for rule in RULES} for k,(z,r) in SCENARIOS.items()}
    groups={'stable':[k for k in REGIMES if k.startswith('stable')],'changing':[k for k in REGIMES if not k.startswith('stable')],'uninformative':[k for k in SCENARIOS if k.startswith('uninformative')],'strong_signal':[k for k in SCENARIOS if k.startswith('strong_signal')]}
    return {'schema':'memoria144.v1','rows':rows,'summary':{g:{rule:{m:str(sum(F(rows[k][rule][m]) for k in ks)/len(ks)) for m in ('accuracy','state_brier','predictive_brier')} for rule in RULES} for g,ks in groups.items()},'path_evaluations':len(rows)*len(RULES)*len(PATHS),'residues':['Calibration depends on the evaluation distribution, not solely on the filter.','Finite likelihood ratios cannot uniquely identify changes versus observation noise.','The mixture assumes a fixed finite set of hazards and a fixed observation likelihood; no human or neural calibration.']}
