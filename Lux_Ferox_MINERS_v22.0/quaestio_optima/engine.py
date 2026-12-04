"""Information from one binary observation, in the four fixed SCMs of lot 132."""
from fractions import Fraction as F
from math import log2
from causalitas.engine import MODELS, distribution, marginal

ARMS=('X0','X1','Y0','Y1')
PRIOR=(F(1,4),)*4
COSTS=(1,1,2,2)  # nominal, not energy

def probabilities():
    return tuple(tuple(marginal(distribution(m,**({'do_x':int(a[1])} if a[0]=='X' else {'do_y':int(a[1])})),1 if a[0]=='X' else 0) for m in MODELS) for a in ARMS)

def entropy(p):
    return -sum(float(x)*log2(float(x)) for x in p if x)

def update(prior, likelihood):
    if len(prior)!=4 or len(likelihood)!=4 or any(x<0 for x in prior) or sum(prior)!=1 or any(not 0<=x<=1 for x in likelihood):raise ValueError('invalid finite distribution')
    weights=tuple(p*l for p,l in zip(prior,likelihood));mass=sum(weights)
    return mass,tuple(w/mass for w in weights) if mass else None

def run():
    rows={}
    for a,c,p in zip(ARMS,COSTS,probabilities()):
        outcomes=[update(PRIOR,v) for v in (tuple(1-x for x in p),p)]
        gain=entropy(PRIOR)-sum(float(m)*entropy(q) for m,q in outcomes if m)
        rows[a]={'p1':list(map(str,p)),'cost':c,'information_bits':gain,'bits_per_unit':gain/c,'posteriors':[list(map(str,q)) for _,q in outcomes]}
    return {'schema':'quaestio135.v1','prior':list(map(str,PRIOR)),'observational_information_bits':0.0,'arms':rows}
