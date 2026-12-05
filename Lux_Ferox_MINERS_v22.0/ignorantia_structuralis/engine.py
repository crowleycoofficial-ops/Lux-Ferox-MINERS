"""Structural non-identifiability on the fixed four-model class."""
from fractions import Fraction as F
from causalitas.engine import MODELS,distribution
from contrafactualis.engine import effect_bounds
from quaestio_optima.engine import PRIOR,entropy,probabilities

def run():
    # All observation laws, single interventions, and joint clamps.
    sigs={m:tuple(tuple(distribution(m,x,y).values()) for x in (None,0,1) for y in (None,0,1)) for m in MODELS}
    classes={}
    for m,s in sigs.items():classes.setdefault(s,[]).append(m)
    groups=list(classes.values());masses=[sum(PRIOR[MODELS.index(m)] for m in g) for g in groups]
    residual=entropy(PRIOR)-entropy(masses)
    # Couplings of Y0 and Y1: t=P(1,1) in [0,1/4]. Exact grid samples; endpoints sharp.
    couplings=[]
    for t in (F(0),F(1,16),F(1,8),F(3,16),F(1,4)):
        q=(t,F(3,4)-t,F(1,4)-t,t)
        couplings.append({'joint':list(map(str,q)),'p_change':str(q[1]+q[2])})
    return {'schema':'ignorantia135.v1','classes':groups,'class_masses':list(map(str,masses)),'initial_entropy_bits':entropy(PRIOR),'minimum_expected_entropy_bits':residual,'maximum_information_bits':entropy(masses),'maximum_map_accuracy':str(sum(max(PRIOR[MODELS.index(m)] for m in g) for g in groups)),'change_bounds':list(map(str,effect_bounds(F(1,4),F(3,4)))),'couplings':couplings,'residues':[{'kind':'structural_nonidentifiability','detail':'Forward XOR and monotone have equal distributions under every available clamp; repeating independent experiments cannot distinguish them.'},{'kind':'finite_sample_uncertainty','detail':'Exact model laws are not available as an oracle in the finite-sample protocols.'},{'kind':'scope_limit','detail':'Four synthetic SCMs only; costs nominal, not measured.'}]}
