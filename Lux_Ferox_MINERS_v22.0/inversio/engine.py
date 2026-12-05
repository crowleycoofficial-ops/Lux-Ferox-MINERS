"""Finite inverse problem for twelve-position abstract decorative motifs."""
from itertools import combinations
from collections import Counter
from cognitio_geometrica import engine as geo
from nidus_ferox.engine import require,sha

def catalog():
    return dict(sorted(Counter(geo.canonical(p) for p in combinations(range(12),4)).items()))

def invert(observed):
    require(type(observed) in (tuple,list) and len(observed)==7,'seven independent autocorrelation lags required')
    require(all(v is None or type(v) is int and 0<=v<=4 for v in observed),'invalid count')
    return [p for p in catalog() if all(v is None or geo.autocorrelation(p)[k]==v for k,v in enumerate(observed))]

def run():
    cat=catalog(); obs=geo.autocorrelation(geo.A)[:7]
    stages=[]
    for k in range(8):
        data=obs[:k]+[None]*(7-k); candidates=invert(data)
        stages.append({'observed':data,'classes':len(candidates),'labelled_subsets':sum(cat[p] for p in candidates),'candidates':[list(p) for p in candidates]})
    groups={}
    for p,w in cat.items():
        groups.setdefault(tuple(geo.autocorrelation(p)),[]).append({'points':list(p),'multiplicity':w})
    ambiguities=[{'signature':list(k),'candidates':v} for k,v in groups.items() if len(v)>1]
    return {'schema':'inversio.report.v1','source_sha256':sha(geo.run()),'subsets':sum(cat.values()),'classes':len(cat),'signatures':len(groups),'stages':stages,'ambiguities':ambiguities,'inconsistent_candidates':len(invert([4,4,4,4,4,4,4])),'residues':[{'kind':'INVERSE_NON_UNIQUE','scope':'full autocorrelation on four points in twelve positions','candidates':ambiguities[0]['candidates']}]}
