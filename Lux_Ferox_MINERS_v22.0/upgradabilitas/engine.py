"""Lot 167: predetermined civil ventilation upgrade policies; exact ledger."""
from fractions import Fraction as F
from durabilitas.engine import REGIMES,HORIZON,DEMAND_H
from modularitas.engine import compatibility
POLICIES=('legacy','at_expiry','early_module','early_whole')
SCENARIOS=('nominal','protocol_retired','efficiency_requirement','unqualified','combined')
PRICES=(F(3,20),F(3,10)); DISCOUNT=F(1,25)
def simulate(regime,policy,scenario,price):
    if policy not in POLICIES or scenario not in SCENARIOS or price not in PRICES: raise ValueError('fixed benchmark only')
    bl,ml,rate=REGIMES[regime]; body=age=0; module='legacy'; rows=[]; purchased=10; terril=0
    for year in range(1,HORIZON+1):
        expired=age>=ml; body_expired=body>=bl
        planned=year==2 and policy in ('early_module','early_whole')
        wants=(policy!='legacy' and (expired or body_expired or planned or module=='efficient'))
        qualified=scenario not in ('unqualified','combined')
        target='efficient' if wants and compatibility('existing','efficient',qualified)=='COMPATIBLE_IN_MODEL' else 'legacy'
        blocked=wants and target!='efficient'
        # An unsuccessful elective upgrade is deferred; a worn module is repaired with legacy.
        elective=planned and target!=module
        event='replace' if body_expired or (elective and policy=='early_whole') else 'repair' if expired or elective else 'none'
        added=removed=cost=down=0; premature=0
        if event!='none':
            if elective and not expired and not body_expired: premature=1
            added=removed=10 if event=='replace' else 2
            cost=(600 if event=='replace' else 160)+(60 if target=='efficient' else 0)
            down=100 if event=='replace' else 50
            if event=='replace': body=0
            age=0; module=target
        purchased+=added;terril+=removed
        service=DEMAND_H-down
        intensity=F(1,5)+rate*age if module=='legacy' else F(7,50)+rate*age/2
        protocol_ok=not (year>=7 and scenario in ('protocol_retired','combined') and module=='legacy')
        efficiency_ok=not (year>=7 and scenario in ('efficiency_requirement','combined') and intensity>F(9,50))
        qualified_service=service if protocol_ok and efficiency_ok else 0
        energy=service*intensity; operating=energy*price
        pv=F(cost)/(1+DISCOUNT)**(year-1)+operating/(1+DISCOUNT)**year
        assert purchased==10+terril
        rows.append(dict(year=year,event=event,module=module,body_age=body,module_age=age,upgrade_blocked=blocked,premature=premature,added_kg=added,removed_kg=removed,purchase_eur=cost,physical_service_h=service,qualified_service_h=qualified_service,protocol_ok=protocol_ok,efficiency_ok=efficiency_ok,energy_kwh=str(energy),intensity_kwh_h=str(intensity),energy_eur=str(operating),present_cost_eur=str(pv)))
        body+=1;age+=1
    total=lambda k:sum(F(r[k]) for r in rows)
    service=int(total('physical_service_h')); qs=int(total('qualified_service_h')); energy=total('energy_kwh'); purchase=600+total('purchase_eur'); cost=purchase+energy*price
    return dict(regime=regime,policy=policy,scenario=scenario,price_eur_kwh=str(price),rows=rows,physical_service_h=service,qualified_service_h=qs,unmet_qualified_h=HORIZON*DEMAND_H-qs,energy_kwh=str(energy),purchased_kg=purchased,terril_kg=terril,retained_kg=10,purchase_eur=str(purchase),tco_eur=str(cost),discounted_cost_eur=str(600+total('present_cost_eur')),cost_per_qualified_h=str(cost/qs) if qs else None,premature_events=int(total('premature')))
def run():
    return {'schema':'upgradabilitas167.v1','scope':'Fixed synthetic policies. Mechanical service continues despite missing fictional contract features; no real ventilation or safety qualification. No logistics, embodied energy, labor, salvage or taxes.', 'rows':[simulate(r,p,s,e) for r in REGIMES for p in POLICIES for s in SCENARIOS for e in PRICES], 'physical_validation':False}
