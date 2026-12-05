"""Plan synthetic manufacturing; never claims actual execution or qualification."""
from itertools import product
from conceptio_generativa.engine import generate, HOUSINGS
from processus_fabrilis.engine import plans
from assemblatio.engine import operations,schedule
from generatio_technologica.engine import PROFILES
ALL={'forming_station','precision_station','bench','metrology','testbench'}
PROFILES_F={'equipped':(PROFILES['stocked'],2100,ALL),'limited':(PROFILES['limited'],1200,ALL-{'forming_station'}),'no_test':(PROFILES['stocked'],2100,ALL-{'testbench'})}
def inspect(measurement,uncertainty,lower,upper):
    if any(type(x) is not int for x in (measurement,uncertainty,lower,upper)) or uncertainty<0 or lower>upper: raise ValueError('invalid interval')
    lo,hi=measurement-uncertainty,measurement+uncertainty
    return 'conforming_in_model' if lower<=lo and hi<=upper else 'nonconforming_in_model' if hi<lower or lo>upper else 'indeterminate'
def evaluate(c,p,profile,budget,deadline,power):
    inv,raw,stations=PROFILES_F[profile]
    # Replace the historical housing price with synthetic raw material + process price (1 EUR per 100 g, rounded up).
    cost=c['cost_eur']-HOUSINGS[c['housing']][3]+p['process_cost_eur']+(p['gross_g']+99)//100
    timeline=schedule(operations(c,p),stations); reasons=[]
    if p['gross_g']>raw: reasons.append('raw_material')
    if c['count']>inv['stock'].get(c['fan'],0): reasons.append('fan_stock')
    if c['controller'] not in inv['controllers']: reasons.append('controller_stock')
    if cost>budget: reasons.append('budget')
    if c['power_w']>power: reasons.append('power')
    if timeline['status']!='scheduled': reasons.append('equipment')
    elif timeline['duration_min']>deadline: reasons.append('deadline')
    return {'concept':c,'process':p,'schedule':timeline,'cost_eur':cost,'reasons':reasons,'admissible':not reasons,'residue_status':'projected_terril_candidate','physical_execution':False}
def select(demand,budget,deadline,power,profile):
    if any(type(x) is not int or x<0 for x in (demand,budget,deadline,power)) or demand==0: raise ValueError('invalid bounds')
    rows=[evaluate(c,p,profile,budget,deadline,power) for c in generate() for p in plans(c)]
    good=[r for r in rows if r['admissible']]
    key=lambda r:(-min(demand,r['concept']['flow_m3h']),r['concept']['power_w'],r['cost_eur'],r['process']['gross_g'],r['schedule']['duration_min'],r['concept']['id'],r['process']['route'])
    winner=min(good,key=key,default=None)
    return {'demand':demand,'budget':budget,'deadline':deadline,'power':power,'profile':profile,'candidate_count':len(rows),'admissible_count':len(good),'selected':winner,'status':'no_plan' if winner is None else 'full_model_service' if winner['concept']['flow_m3h']>=demand else 'partial_model_service','qualification':'not_performed','physical_execution':False}
def run(): return [select(*x) for x in product((60,120,180),(250,500),(45,100),(100,200),PROFILES_F)]
