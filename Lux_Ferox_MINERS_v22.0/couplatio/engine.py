"""Lot 175: exact sampled scalar feedback model, not a physical controller."""
from fractions import Fraction as F
from itertools import product
A=(F(1,2),F(3,4)); K=(F(0),F(1),F(3),F(5)); TARGET=F(80)
def simulate(a,k,x0=F(0),steps=12):
    if not 0<=a<1 or k<0 or steps<0: raise ValueError('invalid model')
    x=F(x0); xs=[x]; pole=a-(1-a)*k
    for _ in range(steps):
        x=a*x+(1-a)*(TARGET+k*(TARGET-x)); xs.append(x)
    return {'a':str(a),'k':str(k),'pole':str(pole),'trajectory':[str(v) for v in xs]}
def run(): return {'schema':'couplatio175.v1','rows':[simulate(a,k) for a,k in product(A,K)],'physical_validation':False}
