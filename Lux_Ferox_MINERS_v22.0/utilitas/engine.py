"""Partial environmental accounting on a fixed civil insulation benchmark."""
from fractions import Fraction as F
from praxis.engine import VARIANTS,SCENARIOS,finance,LIFE
from metrologia_ii.engine import run as metro
EMBODIED={'A':F(600),'B':F(1100),'C':F(2000)} # synthetic kg CO2e
FACTORS=(F(1,20),F(1,5),F(3,10)) # synthetic kg CO2e per delivered useful kWh

def run():
    m=metro();rows=[]
    for v in VARIANTS:
        for s in SCENARIOS:
            for b in ('nominal','conservative'):
                du=None if b=='nominal' else F(m['reductions']['nominal'][v]['delta_u_lower']);f=finance(v,s,du);e=F(f['annual_heat_saved_kwh']); embodied=EMBODIED[v]
                for factor in FACTORS:
                    avoided=e*factor;net=LIFE*avoided-embodied
                    rows.append({'variant':v,'scenario':s,'basis':b,'factor':str(factor),'annual_heat_saved_kwh':str(e),'lifetime_heat_saved_kwh':str(LIFE*e),'embodied_kg_co2e':str(embodied),'annual_avoided_kg_co2e':str(avoided),'net_avoided_kg_co2e':str(net),'carbon_payback_years':str(embodied/avoided) if avoided else None,'break_even_factor':str(embodied/(LIFE*e)) if e else None,'unlevered_npv':f['npv_eur']})
    central=[r for r in rows if r['scenario']=='central' and r['basis']=='nominal' and r['factor']=='1/5']
    # maximize lifetime energy, net carbon and NPV, no scalar weighting.
    keys=('lifetime_heat_saved_kwh','net_avoided_kg_co2e','unlevered_npv')
    def dominates(a,b):return all(F(a[k])>=F(b[k]) for k in keys) and any(F(a[k])>F(b[k]) for k in keys)
    pareto=[r['variant'] for r in central if not any(dominates(a,r) for a in central)]
    return {'schema':'utilitas156.v1','rows':rows,'central_pareto':pareto,'assumptions':{'embodied_kg_co2e':{k:str(v) for k,v in EMBODIED.items()},'heat_factors':list(map(str,FACTORS)),'years':LIFE,'boundary':'incremental upfront embodied and avoided delivered heat only; no full LCA, rebound, end-of-life or verified EPD'},'physical_validation':False}
