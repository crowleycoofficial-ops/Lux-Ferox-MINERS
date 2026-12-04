"""Bounded linear degradation, not a statistical lifetime prediction."""
from itertools import product

def estimate(lo,hi,rate_lo,rate_hi,limit=100):
    if not all(type(v) is int for v in (lo,hi,rate_lo,rate_hi,limit)) or not 0<=lo<=hi or not 0<=rate_lo<=rate_hi or limit<=0: raise ValueError('invalid bounds')
    # First integer time at which threshold is reached; None denotes unbounded.
    def crossing(w,r): return 0 if w>=limit else (limit-w+r-1)//r if r else None
    return {'earliest_h':crossing(hi,rate_hi),'latest_h':crossing(lo,rate_lo),'physical_validation':False}

def run():
    return {'schema':'prognostica181.v1','rows':[{'wear':[lo,hi],'rate':[a,b],**estimate(lo,hi,a,b)} for (lo,hi),(a,b) in product([(0,10),(40,60),(80,90),(95,105)],[(0,0),(0,2),(1,3),(4,5)])]}
