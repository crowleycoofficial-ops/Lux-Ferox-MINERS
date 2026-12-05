"""Finite, offline graph-partition hypothesis laboratory; no external execution."""
from fractions import Fraction as F
from itertools import combinations, permutations
from random import Random
from functools import lru_cache
from morphismus.engine import mat, mm, transpose, eye, minus, scale, zero, strings, mv

HYPOTHESES=('all_commute','connected_sufficient','regular_necessary','cross_equitable_iff')

def canonical(n,edges):
    h=n//2; blocks=(tuple(range(h)),tuple(range(h,n)))
    return min(tuple(sorted(tuple(sorted((p[i],p[j]))) for i,j in edges))
               for a,b in (blocks,blocks[::-1]) for x in permutations(a) for y in permutations(b) for p in (x+y,))

def features(n,edges):
    deg=[sum(i in e for e in edges) for i in range(n)]; seen={0}
    while True:
        nxt=seen|{b for a,b in edges if a in seen}|{a for a,b in edges if b in seen}
        if nxt==seen:break
        seen=nxt
    return {'edges':len(edges),'spread':max(deg)-min(deg),'regular':len(set(deg))==1,'connected':len(seen)==n,'degree_variance_numerator':n*sum(d*d for d in deg)-sum(deg)**2}

@lru_cache(maxsize=2)
def corpus(n):
    if n not in (4,6):raise ValueError('fixed corpus only')
    edges=tuple(combinations(range(n),2));rng=Random(114);groups=[]
    for k in range(len(edges)+1):
        options=list(combinations(edges,k))
        groups.extend(options if n==4 or len(options)<=8 else rng.sample(options,8))
    reps=sorted({canonical(n,e) for e in groups})
    return tuple({'id':f'{n}:{i:03d}','n':n,'edges':e,'features':features(n,e)} for i,e in enumerate(reps))

def evaluate(c):
    n=c['n'];h=n//2;edges=c['edges']; f=c['features']
    l=mat([[sum(i in e for e in edges) if i==j else -int(tuple(sorted((i,j))) in edges) for j in range(n)] for i in range(n)])
    s=mat([[int(i//h==j) for j in range(2)] for i in range(n)]);p=scale(transpose(s),F(1,h))
    a=minus(eye(n),scale(l,F(1,8)));b=mm(mm(p,a),s);defect=minus(mm(p,a),mm(b,p));ok=zero(defect)
    cross=[sum(i in e and e[0]//h!=e[1]//h for e in edges) for i in range(n)]
    equitable=len(set(cross[:h]))==len(set(cross[h:]))==1
    witness=next(({'basis':j,'defect':list(map(str,mv(defect,tuple(F(i==j) for i in range(n)))))} for j in range(n) if any(r[j] for r in defect)),None)
    refutes=[name for name,fail in zip(HYPOTHESES,(not ok,f['connected'] and not ok,ok and not f['regular'],equitable!=ok)) if fail]
    return {'id':c['id'],'n':n,'edges':[list(e) for e in edges],'features':f,'commutes':ok,'cross_equitable':equitable,'defect':strings(defect),'witness':witness,'refutes':refutes}

def run():
    rows=[evaluate(c) for n in (4,6) for c in corpus(n)]
    return {'schema':'heterodoxia.fixed.v1','cases':rows,'counts':{str(n):sum(r['n']==n for r in rows) for n in (4,6)},'hypotheses':{h:sum(h in r['refutes'] for r in rows) for h in HYPOTHESES},'physical_validation':False}
