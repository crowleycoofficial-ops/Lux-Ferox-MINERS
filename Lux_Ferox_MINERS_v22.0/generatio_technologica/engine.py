"""Resource-constrained selection of synthetic concepts for later validation."""
from itertools import product
from conceptio_generativa.engine import generate,FANS,CONTROLLERS,HOUSINGS
from optimizatio_multiobjectiva.engine import pareto,objectives
PROFILES={'stocked':{'stock':{'A':3,'B':3,'C':3},'controllers':list(CONTROLLERS),'material_g':1500,'tools':['driver'],'test_capabilities':['flow','power','mounting','replacement']},'limited':{'stock':{'A':2,'B':1,'C':0},'controllers':['c24small'],'material_g':1000,'tools':['driver'],'test_capabilities':['flow','power','mounting','replacement']},'unmeasured':{'stock':{'A':3,'B':3,'C':3},'controllers':list(CONTROLLERS),'material_g':1500,'tools':['driver'],'test_capabilities':['power','mounting','replacement']}}
def assess(c,power,budget,profile):
    if type(power) is not int or power<0 or type(budget) is not int or budget<0: raise ValueError('invalid bounds')
    reasons=list(c['interface_rejections'])
    if c['power_w']>power: reasons.append('power_budget')
    if c['cost_eur']>budget: reasons.append('cost_budget')
    if c['count']>profile['stock'].get(c['fan'],0): reasons.append('fan_stock')
    if c['controller'] not in profile['controllers']: reasons.append('controller_stock')
    if c['housing_material_g']>profile['material_g']: reasons.append('material_stock')
    if not set(c['tools'])<=set(profile['tools']): reasons.append('tools')
    if not c['repairable_in_model']: reasons.append('repairability')
    if not set(c['verification_plan'])<=set(profile['test_capabilities']): reasons.append('test_capability')
    return reasons
def select(demand,power,budget,profile):
    if type(demand) is not int or demand<=0: raise ValueError('invalid demand')
    if profile not in PROFILES: raise ValueError('unknown profile')
    cs=generate(); rejected={}; admissible=[]
    for c in cs:
        reasons=assess(c,power,budget,PROFILES[profile]);
        if reasons: rejected[c['id']]=reasons
        else: admissible.append(c)
    front=pareto(admissible,demand)
    winner=min(front,key=lambda c:(*objectives(c,demand),c['id']),default=None)
    return {'demand_m3h':demand,'power_limit_w':power,'budget_eur':budget,'profile':profile,'admissible_count':len(admissible),'pareto_ids':[c['id'] for c in front],'rejected':rejected,'selected':winner,'status':'no_candidate' if winner is None else 'meets_model_demand' if winner['flow_m3h']>=demand else 'partial_model_service','physical_validation':False}
def run(): return [select(*x) for x in product((60,120,180),(100,200),(200,400),PROFILES)]
