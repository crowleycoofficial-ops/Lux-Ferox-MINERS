"""Compare information loss under explicit finite priors, no physical inference."""
from collections import defaultdict
from math import log2
from cognitio_geometrica import engine as geo
from inversio.engine import catalog
from nidus_ferox.engine import require

def gaps(p):
    p=geo.validate(p)
    return tuple(sorted((p[(i+1)%4]-p[i])%12 for i in range(4)))

def signature(p,name):
    p=geo.validate(p)
    if name=='cardinality':return (len(p),)
    if name=='autocorrelation':return tuple(geo.autocorrelation(p))
    if name=='max_gap':return (max(gaps(p)),)
    if name=='gap_multiset':return gaps(p)
    if name=='canonical':return geo.canonical(p)
    raise ValueError('unknown representation')

NAMES=('cardinality','max_gap','gap_multiset','autocorrelation','canonical')
def partition(names):
    require(type(names) is tuple and 1<=len(names)<=len(NAMES) and len(set(names))==len(names) and all(n in NAMES for n in names),'invalid representation tuple')
    groups=defaultdict(list)
    for p in catalog():groups[tuple(signature(p,n) for n in names)].append(p)
    return list(groups.values())

def entropy(weights):
    total=sum(weights)
    return -sum(w/total*log2(w/total) for w in weights if w)

def metrics(names):
    cat=catalog();groups=partition(names);out={'representations':list(names),'signatures':len(groups),'singleton_classes':sum(len(g)==1 for g in groups),'max_candidates':max(map(len,groups))}
    for prior,weights in [('uniform_classes',{p:1 for p in cat}),('uniform_subsets',cat)]:
        total=sum(weights.values()); h=entropy(list(weights.values())); hy=entropy([sum(weights[p] for p in g) for g in groups]); cond=sum(sum(weights[p] for p in g)/total*entropy([weights[p] for p in g]) for g in groups)
        out[prior]={'class_entropy_bits':h,'signature_entropy_bits':hy,'conditional_entropy_bits':cond,'identity_residual_bits':h-hy-cond,'unique_probability':sum(weights[g[0]] for g in groups if len(g)==1)/total}
    return out

def run():
    return {'schema':'representatio.report.v1','rows':[metrics((n,)) for n in NAMES],'residues':[{'kind':'PRIOR_DEPENDENT_INFORMATION','scope':'class uniform and labelled subset uniform are distinct priors'}]}
