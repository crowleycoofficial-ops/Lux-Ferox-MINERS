"""Counterfactuals reuse the same exogenous unit; factual conditioning precedes intervention."""
from fractions import Fraction as F
from causalitas.engine import MODELS,UNITS,OUTCOMES,evaluate

def counterfactual(model,x,y):
    units=[u for u in UNITS if evaluate(model,u)==(x,y)]
    if not units: raise ValueError('impossible factual condition')
    alt=[evaluate(model,u,do_x=1-x)[1] for u in units]
    return {'units':len(units),'p_y_alt_1':str(F(sum(alt),len(alt))), 'p_y_changes':str(F(sum(v!=y for v in alt),len(alt)))}

def effect_bounds(p0,p1):
    """Sharp bounds on P(Y0 != Y1) from Bernoulli marginals only."""
    if not (0<=p0<=1 and 0<=p1<=1):raise ValueError('invalid marginal')
    return abs(p1-p0),min(p0+p1,2-p0-p1)

def run():
    rows={}
    for m in MODELS:
        pairs=[(evaluate(m,u,do_x=0)[1],evaluate(m,u,do_x=1)[1]) for u in UNITS]
        rows[m]={'conditional':{f'{x}{y}':counterfactual(m,x,y) for x,y in OUTCOMES},'response_types':{f'{a}{b}':str(F(pairs.count((a,b)),len(pairs))) for a,b in OUTCOMES},'p_individual_effect_nonzero':str(F(sum(a!=b for a,b in pairs),len(pairs)))}
    return {'schema':'contrafactualis.fixed.v1','rows':rows,'conditional_queries':16,'sharp_bounds_forward':[str(v) for v in effect_bounds(F(1,4),F(3,4))],'residues':[{'kind':'observational_underdetermination','detail':'Equal observational joint distributions do not identify causal direction.'},{'kind':'interventional_underdetermination','detail':'Forward XOR and monotone models share intervention distributions but differ in individual response.'},{'kind':'scope_limit','detail':'Fixed finite synthetic structural models; no physical validation or discovery of real causal relations.'}]}
