from collections import Counter,defaultdict
from math import log2
from nidus_ferox.engine import require,sha
from palaeologia.engine import TEMPLATES,N

def entropy(counts):
    n=sum(counts);return -sum((v/n)*log2(v/n) for v in counts if v) if n else 0.

def prediction(h,point):
    fragment,x,y=point;require(fragment in ('A','B') and type(x) is int and type(y) is int and 0<=x<N and 0<=y<N,'point')
    return TEMPLATES[h[fragment]][y][x]

def score(hypotheses,points):
    require(bool(hypotheses),'empty hypotheses')
    groups=defaultdict(list)
    for h in hypotheses:groups[tuple(prediction(h,p) for p in points)].append(h)
    n=len(hypotheses);prior=entropy(Counter(h['class'] for h in hypotheses).values())
    post=sum(len(g)/n*entropy(Counter(h['class'] for h in g).values()) for g in groups.values())
    return {'points':[list(p) for p in points],'prior_entropy_bits':prior,'expected_posterior_entropy_bits':post,'gain_bits':prior-post,'outcomes':[{'pixels':list(k),'count':len(g),'classes':dict(sorted(Counter(h['class'] for h in g).items()))} for k,g in sorted(groups.items())]}

def run(paleo,questions):
    require(questions['source_sha256']==sha(paleo),'source mismatch')
    # Equal count, no repeated noisy sensor assumption; repetition is the same pixel.
    protocols={'repeat_A':(('A',1,0),('A',1,0)),'two_A':(('A',1,0),('A',3,0)),'cross_fragment':(('A',1,0),('B',1,0))}
    for points in protocols.values():
        for frag,x,y in points:require(next(o for o in paleo['observations'] if o['id']==frag)['pixels'][y][x] is None,'already observed')
    reports={name:score(questions['hypotheses'],points) for name,points in protocols.items()}
    return {'schema':'discriminatio.report.v1','source_sha256':sha(questions),'protocols':reports,'synthetic':True,'cost_scope':'two noiseless pixel queries, not physical measurement cost'}
