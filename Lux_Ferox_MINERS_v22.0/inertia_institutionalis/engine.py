"""Separate belief from an abstract switching-cost decision rule."""
from fractions import Fraction as F
from ego_scientificum.engine import PATHS,REGIMES,N,weights,trajectory
COSTS=(F(0),F(1,4),F(3,4))
COMMON_COST=F(1,4)

def actions(posts,c,initial=0):
    if not 0<=c<=1 or initial not in (0,1):raise ValueError('invalid toy decision cost')
    a=initial;out=[]
    for p in posts:
        if not 0<=p<=1:raise ValueError('invalid posterior')
        # Myopic expected reduction of misclassification loss, not an optimal policy.
        gain=(2*p-1) if a==0 else (1-2*p)
        if gain>c:a=1-a
        out.append(a)
    return tuple(out)

def evaluate(regime,rule,c):
    errors=switches=F(0)
    for bits,w in zip(PATHS,weights(regime)):
        a=actions(tuple(p for _,p in trajectory(bits,rule)),c)
        errors+=w*sum(x!=z for x,z in zip(a,regime))
        switches+=w*sum(x!=y for x,y in zip(a,(0,)+a[:-1]))
    return {'accuracy':str(1-errors/N),'expected_errors':str(errors),'expected_switches':str(switches),'loss_common_cost':str(errors+COMMON_COST*switches)}

def run():
    return {'schema':'inertia140.v1','common_evaluation_cost':str(COMMON_COST),'initial_action':0,'rows':{k:{str(c):evaluate(z,'HAZARD_1_8',c) for c in COSTS} for k,z in REGIMES.items()},'path_evaluations':len(REGIMES)*len(COSTS)*len(PATHS),'policy_optimality_claimed':False}
