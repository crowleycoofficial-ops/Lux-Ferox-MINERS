from fractions import Fraction as F
from math import sqrt

def propagate(c1,c2,u1,u2,rho):
    c1,c2,u1,u2,rho=map(F,(c1,c2,u1,u2,rho))
    if min(u1,u2)<0 or abs(rho)>1: raise ValueError('invalid covariance')
    variance=(c1*u1)**2+(c2*u2)**2+2*c1*c2*u1*u2*rho
    return {'variance':str(variance),'standard_uncertainty':sqrt(variance),'expanded_k2':2*sqrt(variance)}

def run():
    return {'schema':'incertitudo185.v1','provenance':'synthetic','rows':[{'sign':s,'u2':u,'rho':str(r),**propagate(1,s,2,u,r)} for s in (-1,1) for u in (1,2,3) for r in (-1,F(-1,2),0,F(1,2),1)]}
