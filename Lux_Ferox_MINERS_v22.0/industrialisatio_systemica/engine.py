"""Lot 201: compare expansion choices over two independent resource periods."""
from itertools import product
from capacitas_productiva.engine import BASE,choose
from scalabilitas_fabrilis.engine import count
OPTIONS={'none':(0,None,False),'buy_forming':(55000,'forming_station',False),'internal_forming':(30000,'forming_station',True),'buy_precision':(75000,'precision_station',False),'buy_test':(25000,'testbench',False)}
# A purchased core and a qualified internal integration capability are required.
INTERNAL=[dict(id='exp:fixture',station='forming_station',minutes=60,deps=[]),dict(id='exp:integrate',station='assembly_bench',minutes=30,deps=['exp:fixture']),dict(id='exp:inspect',station='metrology',minutes=15,deps=['exp:integrate'])]
INTERNAL_RAW=500; INTERNAL_ENERGY=50

def compare(demand,horizon,raw_limit,energy_limit,capital_cents,core,qualification):
    for x in (demand,horizon,raw_limit,energy_limit,capital_cents): count(x)
    if type(core) is not bool or type(qualification) is not bool: raise ValueError('invalid evidence flags')
    rows=[]
    for name,(cost,station,internal) in OPTIONS.items():
        reasons=[]
        if cost>capital_cents: reasons.append('capital')
        if name!='none' and not qualification: reasons.append('qualification_unverified')
        if internal and not core: reasons.append('missing_external_core')
        raw=raw_limit-(INTERNAL_RAW if internal else 0); energy=energy_limit-(INTERNAL_ENERGY if internal else 0)
        if min(raw,energy)<0: reasons.append('expansion_resources')
        if reasons: rows.append(dict(option=name,admissible=False,reasons=reasons,evaluated=0)); continue
        p1=choose(demand,BASE,horizon,raw,energy,INTERNAL if internal else ())
        cap=dict(BASE)
        if station: cap[station]=cap.get(station,0)+1
        p2=choose(demand,cap,horizon,raw_limit,energy_limit)
        if p1['best'] is None or p2['best'] is None:
            rows.append(dict(option=name,admissible=False,reasons=['schedule'],evaluated=p1['evaluated']+p2['evaluated'])); continue
        a,b=p1['best'],p2['best']; units=a['units']+b['units']
        rows.append(dict(option=name,admissible=True,reasons=[],units=units,period_units=[a['units'],b['units']],capital_cents=cost,total_cost_cents=cost+a['cost_cents']+b['cost_cents'],raw_g=a['raw_g']+b['raw_g']+(INTERNAL_RAW if internal else 0),energy_wh=a['energy_wh']+b['energy_wh']+(INTERNAL_ENERGY if internal else 0),expansion_material_g=INTERNAL_RAW if internal else 0,capacity_after=cap,periods=[a,b],evaluated=p1['evaluated']+p2['evaluated']))
    best=min((r for r in rows if r['admissible']),key=lambda r:(-r['units'],r['total_cost_cents'],r['energy_wh'],r['raw_g'],r['option']))
    return dict(demand=demand,horizon=horizon,raw_limit=raw_limit,energy_limit=energy_limit,capital_cents=capital_cents,core=core,qualification=qualification,winner=best,candidates=rows,physical_execution=False)

def run(): return [compare(d,h,r,e,c,core,q) for d,h,r,e,c,core,q in product((4,8),(180,360),(8000,16000),(500,),(30000,80000),(False,True),(False,True))]
