"""Finite state observation model, civil ventilation, exact integer arithmetic."""
from itertools import product
# Two 60 m3/h drives; shared supply; additive total-meter bias.
STATES=tuple(product((0,1),(0,1),(0,1),(-60,0,60)))
CHANNELS=('total','a','b','supply')
PROFILES=(('total',),('total','supply'),('total','a','b'),CHANNELS)
def measure(state):
    a,b,s,bias=state
    return {'total':60*s*(a+b)+bias,'a':60*s*a,'b':60*s*b,'supply':s}
def candidates(observation):
    if not isinstance(observation,dict) or any(k not in CHANNELS or type(v) is not int for k,v in observation.items()):
        raise ValueError('invalid observation')
    return [s for s in STATES if all(measure(s)[k]==v for k,v in observation.items())]
def run():
    rows=[]
    for profile in PROFILES:
        groups={}
        for s in STATES:
            y=tuple(measure(s)[k] for k in profile)
            groups.setdefault(y,[]).append(s)
        rows.append({'channels':list(profile),'classes':len(groups),'unique_states':sum(len(v)==1 for v in groups.values()),'max_ambiguity':max(map(len,groups.values())),'states':len(STATES)})
    return {'schema':'observabilitas178.v1','rows':rows,'physical_validation':False}
