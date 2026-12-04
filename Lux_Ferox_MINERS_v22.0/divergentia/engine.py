"""Exact local errors and finite-horizon validity of fixed alternatives."""
from fractions import Fraction as F
from model_pluralis.engine import MODELS, run as plural
TOLERANCES=(F(1,10),F(1))

def discrepancy(a,b):
    return max(abs(F(x)-F(y)) for x,y in zip(a,b))

def window(errors,tolerance):
    good=[i for i,e in enumerate(errors) if e<=tolerance]
    bad=[i for i,e in enumerate(errors) if e>tolerance]
    tail=(bad[-1]+1 if bad else 0)
    return {'qualified_steps':good,'first_qualified':good[0] if good else None,'persistent_from_within_horizon':tail if tail<len(errors) else None}

def run(source=None):
    if source is None:source=plural()
    rows=[]
    for exp in source['experiments']:
        for model in MODELS[1:]:
            errors=[discrepancy(r['excess_K'][MODELS[0]],r['excess_K'][model]) for r in exp['history']]
            rows.append({'case':exp['case'],'profile':exp['profile'],'model':model,'error_K':[str(e) for e in errors], 'max_error_K':str(max(errors)),'max_error_step':errors.index(max(errors)),'final_error_K':str(errors[-1]),'energy_error_J':'0','tolerances':{str(t):window(errors,t) for t in TOLERANCES}})
    return {'schema':'divergentia.report.v1','comparisons':rows,'residues':[{'kind':'GLOBAL_AGREEMENT_LOCAL_DIVERGENCE','case':r['case'],'profile':r['profile'],'model':r['model'],'max_error_K':r['max_error_K']} for r in rows if F(r['max_error_K'])>1]}
