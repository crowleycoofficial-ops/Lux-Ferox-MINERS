"""Lot 163: synthetic calendar-age degradation, not lifetime qualification."""
from fractions import Fraction as F
REGIMES={'mild':(12,5,F(1,100)), 'nominal':(8,3,F(1,50)), 'severe':(6,2,F(1,25))}
HORIZON=12
DEMAND_H=1000
BASE_KWH_H=F(1,5)
def condition(regime,body_age,module_age):
    body_limit,module_limit,rate=REGIMES[regime]
    if min(body_age,module_age)<0:raise ValueError('negative age')
    return {'body_expired':body_age>=body_limit,'module_expired':module_age>=module_limit,'kwh_per_h':BASE_KWH_H+rate*module_age}
def run():
    return {'schema':'durabilitas163.v1','scope':'Hypothetical calendar aging of a civil ventilation service unit, no real lifetime data. Fixed discrete thresholds; no probabilistic failure model.', 'regimes':[{'id':k,'body_life_years':b,'module_life_years':m,'annual_kwh_per_h_increment':str(r),'module_curve':[{'age':a,'kwh_per_h':str(condition(k,0,a)['kwh_per_h']),'expired':condition(k,0,a)['module_expired']} for a in range(m+1)]} for k,(b,m,r) in REGIMES.items()]}
