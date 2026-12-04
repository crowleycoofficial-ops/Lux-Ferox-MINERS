"""Finite deterministic synthetic ventilation experiments, in m³/h."""
from fractions import Fraction as F
from itertools import product
HYPOTHESES=('nominal','restriction','sensor_bias','motor_loss')
# command levels, cost EUR, duration min, energy Wh
EXPERIMENTS={ 'idle':(0,1,1,1), 'low':(40,2,2,3), 'high':(80,4,3,8), 'reference':(40,6,4,5)}
def predict(h,e):
    if h not in HYPOTHESES or e not in EXPERIMENTS: raise ValueError('unknown hypothesis or experiment')
    q=F(EXPERIMENTS[e][0]); true=q if h in ('nominal','sensor_bias') else q/2 if h=='restriction' else min(q,F(20))
    return true if e=='reference' else true+(10 if h=='sensor_bias' else 0)
def partition(e,hypotheses=HYPOTHESES):
    hs=tuple(hypotheses)
    if not hs or len(set(hs))!=len(hs): raise ValueError('empty or duplicate hypotheses')
    groups={}
    for h in hs: groups.setdefault(str(predict(h,e)),[]).append(h)
    return groups
def metrics(e,hs=HYPOTHESES):
    groups=partition(e,hs); sizes=list(map(len,groups.values())); n=sum(sizes)
    return {'groups':groups,'worst_remaining':max(sizes),'separated_pairs':(n*n-sum(s*s for s in sizes))//2}
def run(): return {e:metrics(e) for e in EXPERIMENTS}
