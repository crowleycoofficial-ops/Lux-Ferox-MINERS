"""Fixed offline transitions; no recovery of discarded spatial information."""
from fractions import Fraction as F
from synthesis.engine import CASES,PROFILES,STEPS,C
from fidelitas.engine import history,restrict,lift,error
from nidus_ferox.engine import require
TOLS=(F(1),F(1,10))

def switch(case,profile,tol):
    require(tol in TOLS,'unknown fixed tolerance')
    g,a=CASES[case];u=1-a;v=u-g*sum(1/c for c in C)
    ref=history(case,profile,'local');m=restrict(PROFILES[profile]);d=PROFILES[profile][0]-PROFILES[profile][1];out=[];at=None
    for t in range(STEPS+1):
        if at is None and abs(d)*max(C)/sum(C)<=tol:at=t
        out.append(lift(m,d if at is None else F(0)))
        if t<STEPS:
            m*=u
            if at is None:d*=v
    errors=[error(x,y) for x,y in zip(ref,out)]
    require(max(errors)<=tol,'bound violation')
    require(all(restrict(x)==restrict(y) for x,y in zip(ref,out)),'mean mismatch')
    return {'case':case,'profile':profile,'tolerance_K':str(tol),'switch_step':at,'max_error_K':str(max(errors)),'final_error_K':str(errors[-1]),'mean_only_transitions':0 if at is None else STEPS-at,'history':[[str(x) for x in pair] for pair in out]}

def run():
    rows=[switch(c,p,tol) for c in CASES for p in PROFILES for tol in TOLS]
    first=PROFILES['gradient'];second=PROFILES['uniform'];m=restrict(first)
    require(m==restrict(second) and first!=second,'counterexample missing')
    return {'schema':'transitio.report.v1','experiments':rows,'roundtrip':{'initial_gradient_K':list(map(str,first)),'initial_uniform_K':list(map(str,second)),'shared_mean_K':str(m),'lifted_K':list(map(str,lift(m))),'gradient_roundtrip_error_K':str(error(first,lift(m))),'retained_gap_roundtrip_exact':lift(m,first[0]-first[1])==first},'residues':[{'kind':'LOSSY_TRANSITION','note':'Projection to weighted mean loses gap; returning to local state with zero gap is not recovery.'},{'kind':'BOUND_SCOPE','note':'Switch bound uses known fixed nonnegative decay factors and exact initial state; not a general adaptive PDE method.'}]}
