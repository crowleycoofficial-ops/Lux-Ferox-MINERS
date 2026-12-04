"""Exact likelihoods for independent fresh units; fixed nonadaptive protocols only."""
from fractions import Fraction as F
from itertools import product
from math import comb
from quaestio_optima.engine import PRIOR,COSTS,probabilities,update,entropy

P=probabilities()

def protocol(counts,prior=PRIOR,costs=COSTS):
    if len(counts)!=4 or any(type(n) is not int or n<0 or n>8 for n in counts) or sum(counts)>8:raise ValueError('outside bounded benchmark')
    tables=[[tuple(F(comb(n,k))*p**k*(1-p)**(n-k) for p in ps) for k in range(n+1)] for n,ps in zip(counts,P)]
    mass=F(0);expected=0.;map_accuracy=F(0)
    for ks in product(*(range(n+1) for n in counts)):
        likelihood=[]
        for i in range(4):
            v=F(1)
            for t,k in zip(tables,ks):v*=t[k][i]
            likelihood.append(v)
        m,q=update(prior,likelihood)
        mass+=m
        if m:expected+=float(m)*entropy(q);map_accuracy+=m*max(q)
    assert mass==1
    return {'counts':list(counts),'cost':sum(n*c for n,c in zip(counts,costs)),'draws':sum(counts),'expected_entropy_bits':expected,'information_bits':entropy(prior)-expected,'map_accuracy':str(map_accuracy)}

def run():
    equal_cost_rows=[protocol(ns,costs=(1,1,1,1)) for ns in product(range(9),repeat=4) if sum(ns)<=8]
    equal_best=max(equal_cost_rows,key=lambda r:r['information_bits'])
    all_rows=[protocol(ns) for ns in product(range(9),repeat=4) if sum(n*c for n,c in zip(ns,COSTS))<=8]
    best={}
    for b in (1,2,4,8):
        rows=[r for r in all_rows if r['cost']<=b]
        # Entropy involves logarithms; ties within absolute 1e-12 bits.
        mx=max(r['information_bits'] for r in rows)
        ties=[r for r in rows if abs(r['information_bits']-mx)<=1e-12]
        best[str(b)]={'protocols':len(rows),'best':min(ties,key=lambda r:(r['cost'],r['counts'])),'ties':[r['counts'] for r in ties]}
    return {'schema':'experimentum135.v1','costs':list(COSTS),'protocol_count':len(all_rows),'budgets':best,'rows':all_rows,'equal_cost_sensitivity':{'protocol_count':len(equal_cost_rows),'best_at_8':equal_best},'balanced_cost8':protocol((2,2,1,1))}
