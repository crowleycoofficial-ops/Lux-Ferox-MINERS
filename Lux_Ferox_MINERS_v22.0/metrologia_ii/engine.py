"""Lot 152: interval metrology with entirely synthetic measurements."""
from fractions import Fraction as F
from praxis.engine import BASE_U, VARIANTS, finance
U={'baseline':BASE_U,**{v:r[0] for v,r in VARIANTS.items()}}
GRADIENTS=(F(10),F(20),F(30));Q_ERR=F(2,5);T_ERR=F(1,2)
PROFILES=('nominal','bounded_bias','gross_error')
TARGET=F(1,4) # nominal design goal, not a legal criterion

def interval(q,t):
    if t<=T_ERR or q<Q_ERR:raise ValueError('outside positive measurement domain')
    return ((q-Q_ERR)/(t+T_ERR),(q+Q_ERR)/(t-T_ERR))
def measure(u,profile):
    if profile not in PROFILES:raise ValueError('unknown measurement profile')
    rows=[];intervals=[]
    for t in GRADIENTS:
        q=u*t; tm=t
        if profile=='bounded_bias':q+=F(3,10);tm+=F(1,4)
        if profile=='gross_error' and t==20:q+=3
        lo,hi=interval(q,tm);intervals.append((lo,hi))
        rows.append({'observed_flux_w_m2':str(q),'observed_delta_t_k':str(tm),'u_interval':list(map(str,(lo,hi))),'reference_in_interval':lo<=u<=hi})
    lo=max(x[0] for x in intervals);hi=min(x[1] for x in intervals)
    return {'synthetic':True,'rows':rows,'intersection':list(map(str,(lo,hi))) if lo<=hi else None,'consistent':lo<=hi,'reference_in_all':all(r['reference_in_interval'] for r in rows)}
def reduction(base,candidate):
    if base['intersection'] is None or candidate['intersection'] is None:return {'status':'INCONSISTENT','lower_reduction':None,'upper_reduction':None}
    bl,bh=map(F,base['intersection']);cl,ch=map(F,candidate['intersection'])
    lo=1-ch/bl;hi=1-cl/bh
    return {'status':'SYNTHETIC_TARGET_MET' if lo>=TARGET else 'TARGET_NOT_ESTABLISHED','lower_reduction':str(lo),'upper_reduction':str(hi),'delta_u_lower':str(bl-ch),'delta_u_upper':str(bh-cl)}
def run():
    groups={p:{v:measure(u,p) for v,u in U.items()} for p in PROFILES}
    results={p:{v:reduction(g['baseline'],g[v]) for v in VARIANTS} for p,g in groups.items()}
    sensitivity={v:{s:finance(v,s,F(results['nominal'][v]['delta_u_lower'])) for s in ('adverse','central','favorable')} for v in VARIANTS}
    return {'schema':'metrologia.ii152.v1','profiles':groups,'reductions':results,'conservative_finance_nominal_bounds':sensitivity,'measurement_count':sum(len(x['rows']) for g in groups.values() for x in g.values()),'consistent_sets':sum(x['consistent'] for g in groups.values() for x in g.values()),'reference_interval_hits':sum(r['reference_in_interval'] for g in groups.values() for x in g.values() for r in x['rows']),'bounds':{'flux_w_m2':str(Q_ERR),'delta_t_k':str(T_ERR),'target_reduction':str(TARGET)},'physical_validation':False,'note':'Interval intersection assumes one constant U and bounded errors. Consistency does not prove calibration or physical validity.'}
