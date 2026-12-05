"""Two-state synthetic calibration benchmark. No human subjects, no profiling.
Eight independent Bernoulli draws; possible announced midpoint change.
"""
from fractions import Fraction as F
from itertools import product

RULES=('BAYES','PRIOR_FORT','ASYMETRIE','RESET')
REGIMES={'stable_low':(0,)*8,'stable_high':(1,)*8,'switch_up':(0,)*4+(1,)*4,'switch_down':(1,)*4+(0,)*4}
def probability(score):
    odds=F(3)**score;return odds/(1+odds)
def trajectory(bits,rule):
    if rule not in RULES or len(bits)!=8 or any(b not in (0,1) for b in bits):raise ValueError('bounded toy protocol')
    s=-2 if rule=='PRIOR_FORT' else 0;out=[]
    for i,b in enumerate(bits):
        if rule=='RESET' and i==4:s=0
        p=probability(s);s+= (1 if b else -2 if rule=='ASYMETRIE' else -1)
        out.append((p,probability(s)))
    return out

def benchmark(regime,rule):
    mass=F(0);brier=F(0);decision=F(0);costly=F(0);final_brier=F(0);final_accept=F(0)
    for bits in product((0,1),repeat=8):
        w=F(1)
        for b,z in zip(bits,regime):w*=F(3,4) if b==z else F(1,4)
        mass+=w
        t=trajectory(bits,rule)
        for (pre,post),z,b in zip(t,regime,bits):
            pred=F(1,4)+pre/2;brier+=w*(pred-b)**2
            # fixed decision rules, not incentive effects on evidence itself
            decision+=w*((post>F(1,2))==bool(z));costly+=w*((post>F(3,4))==bool(z))
        q=t[-1][1];final_brier+=w*(q-regime[-1])**2;final_accept+=w*(q>F(1,2))
    assert mass==1
    return {'path_count':256,'predictive_brier':str(brier/8),'state_accuracy':str(decision/8),'state_accuracy_threshold_3_4':str(costly/8),'final_state_brier':str(final_brier),'final_accept_high':str(final_accept)}

def run():
    rows={name:{rule:benchmark(reg,rule) for rule in RULES} for name,reg in REGIMES.items()}
    return {'schema':'validatio138.v1','regimes':{k:list(v) for k,v in REGIMES.items()},'rules':list(RULES),'rows':rows,'path_evaluations':4*4*256,'human_validation':False,'residues':['Prior sensitivity is not a diagnosis of cognitive rigidity.','Erasing intervention labels can remove all information; no statistical recovery is assumed.','Synthetic asymmetry and reset are not empirically calibrated human learning rules; reset uses an announced boundary.','A reporting threshold alters decisions, not evidence; institutional motives cannot be inferred.']}
