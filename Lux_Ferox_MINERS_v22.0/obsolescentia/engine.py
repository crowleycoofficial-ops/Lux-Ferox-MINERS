"""Lot 168: distinguish technical condition, contract fit and economic tradeoffs."""
from fractions import Fraction as F
from upgradabilitas.engine import run as upgrades,simulate,PRICES,POLICIES,SCENARIOS
from durabilitas.engine import REGIMES

def compare(base,other):
    saving=F(base['energy_kwh'])-F(other['energy_kwh']); extra=F(other['purchase_eur'])-F(base['purchase_eur'])
    return {'regime':base['regime'],'scenario':base['scenario'],'policy':other['policy'],'energy_saving_kwh':str(saving),'extra_purchase_eur':str(extra),'undiscounted_break_even_eur_kwh':str(extra/saving) if saving>0 else None,'same_physical_service':base['physical_service_h']==other['physical_service_h'],'same_qualified_service':base['qualified_service_h']==other['qualified_service_h'],'qualified_service_delta_h':other['qualified_service_h']-base['qualified_service_h']}
def run():
    rows=upgrades()['rows']; comparisons=[]; counts={}
    for r in rows:
        k=r['scenario']; c=counts.setdefault(k,{'physical_h':0,'qualified_h':0,'protocol_only_years':0,'efficiency_only_years':0,'both_years':0})
        c['physical_h']+=r['physical_service_h']; c['qualified_h']+=r['qualified_service_h']
        for y in r['rows']:
            if not y['protocol_ok'] and not y['efficiency_ok']: c['both_years']+=1
            elif not y['protocol_ok']: c['protocol_only_years']+=1
            elif not y['efficiency_ok']: c['efficiency_only_years']+=1
    for r in REGIMES:
        for s in SCENARIOS:
            b=simulate(r,'legacy',s,PRICES[0])
            for p in POLICIES[1:]: comparisons.append(compare(b,simulate(r,p,s,PRICES[0])))
    return {'schema':'obsolescentia168.v1','scope':'Contract eligibility differs from physical functionality. Break-even excludes financing, discount and differing service; not a recommendation.', 'counts':counts,'comparisons':comparisons,'physical_validation':False}
