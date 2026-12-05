"""Lot 170: fixed replacement cases, one intervention; exact accounting."""
from fractions import Fraction as F
from decompositio_functionalis.engine import ARCHITECTURES,BLOCKS,FUNCTIONS
EVENTS={
 'no_change':((),()),
 'air_failure':(('air',),()),
 'control_failure':(('control',),()),
 'housing_failure':(('housing',),()),
 'protocol':((),('control',)),
 'efficiency':((),('air',)),
 'both_upgrades':((),('air','control')),
}
PRICES=(F(3,20),F(3,10))
QUALIFICATIONS=('model_qualified','unverified')

def simulate(architecture,event,qualification,price):
    if qualification not in QUALIFICATIONS or price not in PRICES: raise ValueError('unknown scenario')
    blocks=ARCHITECTURES[architecture]; failures,upgrades=EVENTS[event]
    admitted=qualification=='model_qualified' or not upgrades
    requested=set(failures)|set(upgrades)
    changed=tuple(b for b in blocks if admitted and requested.intersection(BLOCKS[b][0]))
    retired=tuple(f for f in FUNCTIONS if any(f in BLOCKS[b][0] for b in changed))
    mass=sum((F(str(BLOCKS[b][1])) for b in changed),F(0))
    cost=sum(BLOCKS[b][3 if set(upgrades).intersection(BLOCKS[b][0]) else 2] for b in changed)
    downtime=sum(BLOCKS[b][4] for b in changed)
    physical=1000-downtime if admitted or not failures else 0
    qualified=physical if admitted else 0
    per_hour=F(7,50) if admitted and 'air' in upgrades else F(1,5)
    energy=physical*per_hour
    return {'architecture':architecture,'event':event,'qualification':qualification,'price_eur_kwh':str(price),'status':'SIMULATED' if admitted else 'UNVERIFIED','replaced_blocks':list(changed),'retired_functions':list(retired),'collateral_functions':sorted(set(retired)-requested),'purchased_kg':str(mass),'retired_kg':str(mass),'retained_original_kg':str(10-mass),'physical_service_h':physical,'qualified_service_h':qualified,'downtime_h':1000-physical,'energy_kwh':str(energy),'intervention_eur':cost,'incremental_year_cost_eur':str(cost+energy*price)}

def run():
    return {'schema':'recompositio170.v1','scope':'One fixed event and one year; replacement costs are incremental, existing acquisition sunk. No material or software qualification.','rows':[simulate(a,e,q,p) for a in ARCHITECTURES for e in EVENTS for q in QUALIFICATIONS for p in PRICES]}
