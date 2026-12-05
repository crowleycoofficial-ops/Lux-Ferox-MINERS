"""Exact error identities and their conditions; no inferred empirical validity."""
from fractions import Fraction as F
from synthesis.engine import C, CASES, PROFILES, STEPS
from model_pluralis.engine import MODELS, run as plural
from divergentia.engine import run as diverge
from nidus_ferox.engine import require

def expected_error(model,case,profile,t):
    g,a=CASES[case]; x,y=PROFILES[profile]
    d=abs(x-y)*max(C)/sum(C)
    u=1-a; v=u-g*sum(1/c for c in C)
    if model=='lumped':return d*v**t
    if model=='uncoupled':return d*abs(u**t-v**t)
    raise ValueError('unknown alternative')

def run(source=None, divergences=None):
    if source is None:source=plural()
    if divergences is None:divergences=diverge(source)
    checks=0; rows=[]
    for r in divergences['comparisons']:
        case,profile,model=(r[k] for k in ('case','profile','model'))
        g,a=CASES[case]; x,y=PROFILES[profile]; v=1-a-g*sum(1/c for c in C)
        require(0<=v<=1,'outside fixed monotone regime')
        for t,e in enumerate(r['error_K']):
            require(F(e)==expected_error(model,case,profile,t),'identity mismatch');checks+=1
        tail=r['tolerances']['1/10']['persistent_from_within_horizon']
        # For lumped, nonnegative gap factor gives monotone error for every integer future time.
        rows.append({'case':case,'profile':profile,'model':model,'mean_exact':True,'identity_verified':True,'all_future_from_0_1K':tail if model=='lumped' else None,'future_claim': 'MONOTONE_BOUND' if model=='lumped' and tail is not None else 'NOT_ESTABLISHED_BY_WINDOW','finite_horizon_from_0_1K':tail})
    return {'schema':'metamodelis.report.v1','checks':checks,'relations':rows,'residues':[{'kind':'OBSERVABLE_DEPENDENT_EQUIVALENCE','note':'Energy equality does not imply local temperature equality; finite-horizon uncoupled agreement is not a general validity certificate.'},{'kind':'DISCRETIZATION_SCOPE','note':'All identities refer to the same fixed discrete model, not to continuous PDE or measured material behavior.'}]}
