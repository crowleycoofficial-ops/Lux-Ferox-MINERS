"""Lot 165: exact fixed civil equipment service, cost and mass ledger."""
from fractions import Fraction as F
from durabilitas.engine import REGIMES,HORIZON,DEMAND_H,condition
from reparabilitas.engine import POLICIES,EVENTS,UNIT_KG,UNIT_COST,action
PRICES=(F(3,20),F(3,10)); DISCOUNT=F(1,25)
def simulate(regime,policy,price):
    if price not in PRICES:raise ValueError('fixed benchmark price only')
    body_age=module_age=0;rows=[];terril=0;inputs=UNIT_KG
    for year in range(1,HORIZON+1):
        event=action(regime,policy,body_age,module_age);incoming,removed,cost,downtime=EVENTS[event]
        if event=='replace':body_age=module_age=0
        elif event=='repair':module_age=0
        c=condition(regime,body_age,module_age)
        service=0 if c['body_expired'] or c['module_expired'] else DEMAND_H-downtime
        electricity=service*c['kwh_per_h'];operating=electricity*price
        # Purchases at year start, electricity at year end.
        pv=F(cost)/(1+DISCOUNT)**(year-1)+operating/(1+DISCOUNT)**year
        inputs+=incoming;terril+=removed
        if inputs!=UNIT_KG+terril:raise ArithmeticError('mass balance')
        rows.append(dict(year=year,event=event,body_age=body_age,module_age=module_age,service_h=service,unmet_h=DEMAND_H-service,added_kg=incoming,removed_kg=removed,terril_kg=terril,energy_kwh=str(electricity),purchase_eur=cost,energy_eur=str(operating),present_cost_eur=str(pv)))
        body_age+=1;module_age+=1
    total=lambda k:sum(F(r[k]) for r in rows)
    service=int(total('service_h'));energy=total('energy_kwh');purchase=UNIT_COST+total('purchase_eur');cost=purchase+total('energy_eur');pv=UNIT_COST+total('present_cost_eur')
    return dict(regime=regime,policy=policy,price_eur_kwh=str(price),rows=rows,service_h=service,unmet_h=HORIZON*DEMAND_H-service,electricity_kwh=str(energy),purchased_kg=inputs,terril_kg=terril,retained_kg=UNIT_KG,replacements=sum(r['event']=='replace' for r in rows),repairs=sum(r['event']=='repair' for r in rows),purchase_eur=str(purchase),tco_eur=str(cost),discounted_cost_eur=str(pv),cost_per_service_h=str(cost/service) if service else None)
def run():
    return {'schema':'circulus165.v1','assumptions':{'horizon_years':HORIZON,'annual_demand_h':DEMAND_H,'discount_rate':str(DISCOUNT),'energy_prices_eur_kwh':[str(p) for p in PRICES],'scope':'Fixed synthetic service benchmark. No labor, maintenance beyond events, taxes, financing, salvage, environmental footprint, manufacturing energy or real reliability data. No recovery credit. Calendar age advances even when failed. Terminal equipment retained; no terminal disposal. Service shortfall explicit.'},'rows':[simulate(r,p,e) for r in REGIMES for p in POLICIES for e in PRICES],'physical_validation':False}
