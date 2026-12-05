"""Exact marginalization of the randomly selected intervention label."""
from fractions import Fraction as F
from quaestio_optima.engine import probabilities,entropy,update,PRIOR
from robustitas_bayesiana.engine import priors

def channels(a,b):
    return (tuple(p/2 for p in a),tuple((1-p)/2 for p in a),tuple(p/2 for p in b),tuple((1-p)/2 for p in b))
def information(prior,channel):
    if any(sum(c[i] for c in channel)!=1 for i in range(4)):raise ValueError('not normalized')
    return entropy(prior)-sum(float(m)*entropy(q) for m,q in (update(prior,c) for c in channel) if m)
def run():
    ps=probabilities();rows=[]
    for names,i,j in [('X0_X1',0,1),('Y0_Y1',2,3),('X0_Y0',0,2)]:
        full=channels(ps[i],ps[j]);merged=tuple(tuple(a+b for a,b in zip(full[k],full[k+2])) for k in (0,1))
        metrics=[(information(p,full),information(p,merged)) for p in priors()]
        rows.append({'pair':names,'full_likelihoods':[list(map(str,c)) for c in full],'pooled_likelihoods':[list(map(str,c)) for c in merged],'uniform_full_bits':information(PRIOR,full),'uniform_pooled_bits':information(PRIOR,merged),'min_loss_bits':min(a-b for a,b in metrics),'max_loss_bits':max(a-b for a,b in metrics),'data_processing_checks':sum(a+1e-12>=b for a,b in metrics)})
    return {'schema':'observabilitas138.v1','rows':rows,'prior_count':len(priors())}
