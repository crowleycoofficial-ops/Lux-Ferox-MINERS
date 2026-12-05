"""Robust selection over finite diagnostic candidates; no hardware actuation."""
from itertools import product
from observabilitas_systemica.engine import STATES,PROFILES,measure
from diagnostica_systemica.engine import diagnose
MODES={'off':(0,0),'a':(1,0),'b':(0,1),'both':(1,1)}
def choose(obs,demand,budget):
    if type(demand) is not int or demand<=0 or type(budget) is not int or budget<0:raise ValueError('invalid demand/budget')
    d=diagnose(obs); states=d['candidates']
    if not states:return {'status':'abstain','mode':None,'guaranteed_flow':None,'power_w':None}
    options=[]
    for name,(u,v) in MODES.items():
        power=40*(u+v)
        if power>budget:continue
        flow=min(60*p*(u*a+v*b) for a,b,p,_ in states)
        options.append((min(flow,demand),-power,name,flow))
    _,neg,name,flow=max(options)
    return {'status':'qualified' if flow>=demand else 'degraded' if flow else 'no_guaranteed_service','mode':name,'guaranteed_flow':flow,'power_w':-neg}
def run():
    rows=[]
    for s,profile,demand,budget in product(STATES,PROFILES,(60,120),(40,80)):
        obs={k:measure(s)[k] for k in profile}; rows.append({'truth':list(s),'observation':obs,'demand':demand,'budget':budget,**choose(obs,demand,budget)})
    return {'schema':'adaptatio180.v1','rows':rows,'physical_validation':False,'actual_approval':False}
