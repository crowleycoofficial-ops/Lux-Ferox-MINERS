"""Lot 164: comparison of fixed replacement policies, no hardware control."""
from fractions import Fraction as F
from durabilitas.engine import condition
POLICIES=('replace','modular','run_to_failure','unqualified_fallback')
# Whole unit comprises 8 kg housing and 2 kg service module.
BODY_KG=8; MODULE_KG=2; UNIT_KG=10
UNIT_COST=600; MODULE_COST=160
EVENTS={'none':(0,0,0,0),'replace':(UNIT_KG,UNIT_KG,UNIT_COST,100),'repair':(MODULE_KG,MODULE_KG,MODULE_COST,50)}
def action(regime,policy,body_age,module_age):
    if policy not in POLICIES:raise ValueError('unknown policy')
    c=condition(regime,body_age,module_age)
    if policy=='run_to_failure':return 'none'
    if c['body_expired']:return 'replace'
    if c['module_expired']:return 'repair' if policy=='modular' else 'replace'
    return 'none'
def run():
    return {'schema':'reparabilitas164.v1','policies':list(POLICIES),'body_kg':BODY_KG,'module_kg':MODULE_KG,'initial_unit_eur':UNIT_COST,'events':{k:dict(zip(('input_kg','removed_kg','cost_eur','downtime_h'),v)) for k,v in EVENTS.items()},'qualification':'Modular assumes qualified compatible replacement module; unqualified_fallback does not install it. All removed material stays in TERRIL, no recycling credit.'}
