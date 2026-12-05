"""Lot 151: fixed civil heat-loss scenario; no live prices or funding actions."""
from fractions import Fraction as F

AREA=F(50)
BASE_U=F(6,5)
# U [W/(m² K)], incremental installed cost [EUR], incremental annual upkeep [EUR].
VARIANTS={'A':(F(4,5),F(1200),F(15)), 'B':(F(3,5),F(2400),F(25)), 'C':(F(2,5),F(4200),F(40))}
# heating degree-hours [K h/year], delivered heat price [EUR/kWh], cost multiplier
SCENARIOS={'adverse':(F(30000),F(15,100),F(115,100)), 'central':(F(45000),F(20,100),F(1)), 'favorable':(F(60000),F(30,100),F(1))}
LIFE=15; DISCOUNT=F(4,100); DEBT_FRACTION=F(3,5); DEBT_RATE=F(5,100); DEBT_YEARS=7; DSCR_TARGET=F(6,5)

def annuity(rate,years):
    if rate<0 or type(years) is not int or years<=0:raise ValueError('invalid annuity inputs')
    return sum((1+rate)**(-t) for t in range(1,years+1))
def annual_energy(delta_u,degree_hours):
    if delta_u<0 or degree_hours<0:raise ValueError('negative heat saving or degree-hours')
    return AREA*delta_u*degree_hours/1000

def finance(variant,scenario,delta_u=None):
    u,capex,maintenance=VARIANTS[variant];hours,price,factor=SCENARIOS[scenario];capex*=factor
    saving=annual_energy(BASE_U-u if delta_u is None else delta_u,hours)
    net=saving*price-maintenance
    service=capex*DEBT_FRACTION/annuity(DEBT_RATE,DEBT_YEARS)
    # Unlevered cash flows, no taxes, subsidies, terminal value, inflation or degradation.
    npv=-capex+net*annuity(DISCOUNT,LIFE)
    roi=(LIFE*net-capex)/capex
    cf=tuple(net for _ in range(LIFE)); independent=-capex+sum(c/(1+DISCOUNT)**t for t,c in enumerate(cf,1));assert independent==npv
    return {'capex_eur':str(capex),'annual_heat_saved_kwh':str(saving),'annual_net_eur':str(net),'npv_eur':str(npv),'roi_15yr_undiscounted':str(roi),'simple_payback_years':str(capex/net) if net>0 else None,'annual_debt_service_eur':str(service),'dscr_project_only':str(net/service),'npv_positive':npv>0,'dscr_target_met':net/service>=DSCR_TARGET,'independent_npv':independent==npv}

def run():
    rows={v:{s:finance(v,s) for s in SCENARIOS} for v in VARIANTS}
    return {'schema':'praxis151.v1','application':'synthetic improvement of steady-state heat transmission across 50 m² of a civil building envelope','assumptions':{'area_m2':str(AREA),'baseline_u_w_m2k':str(BASE_U),'variants':{k:list(map(str,x)) for k,x in VARIANTS.items()},'scenarios':{k:list(map(str,x)) for k,x in SCENARIOS.items()},'life_years':LIFE,'discount':str(DISCOUNT),'debt_fraction':str(DEBT_FRACTION),'debt_rate':str(DEBT_RATE),'debt_years':DEBT_YEARS,'hypothetical_dscr_threshold':str(DSCR_TARGET)},'rows':rows,'npv_crosschecks':sum(r['independent_npv'] for v in rows.values() for r in v.values()),'physical_validation':False,'actual_credit_decision':False}
