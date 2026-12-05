"""Enumerate civil ventilation maintenance options under explicit constraints."""
from itertools import product
from prognostica_materialis.engine import estimate

def options(wear,rate,stock,raw,shop,proof,budget,horizon):
    if any(type(x) is not int or x<0 for x in (stock,raw,budget,horizon)) or type(shop) is not bool or type(proof) is not bool: raise ValueError('invalid resources')
    candidates=[]
    for name,cost,delay,spares,material,work,reset in [('retain',0,0,0,0,False,None),('refurbish',40,2,0,0,True,30),('replace',60,1,1,0,False,0),('fabricate_replace',90,4,0,500,True,0)]:
        reasons=[]
        if cost>budget: reasons.append('budget')
        if delay>horizon: reasons.append('horizon')
        if spares>stock: reasons.append('spares')
        if material>raw: reasons.append('material')
        if work and not shop: reasons.append('workshop')
        if reset is not None and not proof: reasons.append('qualification_evidence')
        life=estimate(*(wear if reset is None else (reset,reset)),*rate)['earliest_h']
        service=min(horizon-delay,life if life is not None else horizon) if delay<=horizon else 0
        candidates.append({'mode':name,'cost_eur':cost,'delay_h':delay,'spares_used':spares,'raw_g_used':material,'guaranteed_service_h':service if not reasons else None,'blocked':reasons,'retired_candidate_g':500 if name in ('replace','fabricate_replace') else 0})
    return candidates

def run():
    return {'schema':'therapeutica182.v1','rows':[{'wear':w,'stock':s,'raw_g':r,'shop':a,'proof':q,'budget':b,'options':options(w,(1,3),s,r,a,q,b,24)} for w,s,r,a,q,b in product([(20,30),(70,90)],(0,1),(0,500),(False,True),(False,True),(40,100))]}
