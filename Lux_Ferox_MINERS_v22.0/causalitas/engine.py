"""Finite, binary structural causal examples; exact enumeration, no external actions."""
from fractions import Fraction as F
from itertools import product
MODELS=('forward_xor','common_cause','reverse_xor','forward_monotone')
UNITS=tuple(product(range(2),range(4)))
OUTCOMES=tuple(product(range(2),repeat=2))

def evaluate(model,unit,do_x=None,do_y=None):
    if model not in MODELS or unit not in UNITS or any(v is not None and (type(v) is not int or v not in (0,1)) for v in (do_x,do_y)):
        raise ValueError('outside fixed binary model')
    u,r=unit; noise=int(r==0)
    if model=='reverse_xor':
        y=u if do_y is None else do_y
        x=y^noise if do_x is None else do_x
    else:
        x=u if do_x is None else do_x
        if model=='forward_xor': y=x^noise
        elif model=='common_cause': y=u^noise
        else: y=0 if r==0 else 1 if r==3 else x
        if do_y is not None:y=do_y
    return x,y

def distribution(model,do_x=None,do_y=None):
    states=[evaluate(model,u,do_x,do_y) for u in UNITS]
    return {f'{x}{y}':F(states.count((x,y)),len(states)) for x,y in OUTCOMES}

def marginal(dist,index,value=1):
    return sum((p for xy,p in dist.items() if int(xy[index])==value),F(0))

def encode(d):return {k:str(v) for k,v in d.items()}

def run():
    rows={}
    for model in MODELS:
        d=distribution(model)
        rows[model]={'joint':encode(d),'p_y1_given_x0':str(d['01']/(d['00']+d['01'])),'p_y1_given_x1':str(d['11']/(d['10']+d['11']))}
    return {'schema':'causalitas.fixed.v1','units_per_model':8,'model_count':4,'rows':rows,'observational_classes':len({tuple(v['joint'].items()) for v in rows.values()})}
