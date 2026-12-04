"""Finite prior sensitivity, not a model of human brains."""
from fractions import Fraction as F
from itertools import product
from quaestio_optima.engine import probabilities, entropy, update, ARMS, COSTS
from experimentum_optimum.engine import protocol

PROTOCOLS=((8,0,0,0),(6,0,1,0),(4,0,2,0),(0,0,4,0))
def priors():
    return tuple(tuple(F(x,8) for x in w) for w in product(range(1,6),repeat=4) if sum(w)==8)
def gain(prior,p):
    return entropy(prior)-sum(float(m)*entropy(q) for m,q in (update(prior,p),update(prior,tuple(1-x for x in p))) if m)
def run():
    rows=[]
    for prior in priors():
        gains=[gain(prior,p) for p in probabilities()]
        results=[protocol(c,prior) for c in PROTOCOLS]
        best_i=max(x['information_bits'] for x in results);best_m=max(F(x['map_accuracy']) for x in results)
        rows.append({'prior':list(map(str,prior)),'arm_gains':dict(zip(ARMS,gains)), 'best_arm_per_cost':[a for a,g,c in zip(ARMS,gains,COSTS) if abs(g/c-max(x/y for x,y in zip(gains,COSTS)))<=1e-12], 'protocols':results,'best_information':[i for i,x in enumerate(results) if abs(x['information_bits']-best_i)<=1e-12], 'best_map':[i for i,x in enumerate(results) if F(x['map_accuracy'])==best_m]})
    return {'schema':'robustitas138.v1','prior_count':len(rows),'protocols':list(map(list,PROTOCOLS)),'rows':rows,'information_wins':[sum(i in r['best_information'] for r in rows) for i in range(4)],'map_wins':[sum(i in r['best_map'] for r in rows) for i in range(4)],'arm_per_cost_wins':{a:sum(a in r['best_arm_per_cost'] for r in rows) for a in ARMS}}
