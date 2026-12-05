"""Fixed offline comparison of graph aggregation explanations, exact rational arithmetic."""
from fractions import Fraction as F
from morphismus.engine import mat, mm, minus, scale, eye, mv, strings

MODELS=('zero','legacy','pooled','pairwise')

def geometry(sizes,edges):
    n=sum(sizes); k=len(sizes)
    if k not in (2,3) or n>8 or any(type(h)!=int or h<1 for h in sizes):raise ValueError('fixed mathematical corpus')
    edges=tuple(tuple(e) for e in edges)
    if len(set(edges))!=len(edges) or any(len(e)!=2 or not 0<=e[0]<e[1]<n for e in edges):raise ValueError('invalid simple graph')
    groups=tuple(a for a,h in enumerate(sizes) for _ in range(h))
    d=[[0]*k for _ in range(n)]
    for i,j in edges:
        d[i][groups[j]]+=1;d[j][groups[i]]+=1
    return groups,d

def reference(sizes,edges):
    g,d=geometry(sizes,edges);n=len(g);k=len(sizes);es=set(map(tuple,edges))
    l=mat([[sum(d[i]) if i==j else -int(tuple(sorted((i,j))) in es) for j in range(n)] for i in range(n)])
    s=mat([[int(g[i]==a) for a in range(k)] for i in range(n)])
    p=mat([[F(g[i]==a,sizes[a]) for i in range(n)] for a in range(k)])
    a=minus(eye(n),scale(l,F(1,8)));b=mm(mm(p,a),s)
    return minus(mm(p,a),mm(b,p))

def predict(sizes,edges,model):
    g,d=geometry(sizes,edges);n=len(g);k=len(sizes)
    if model=='zero':return mat([[0]*n for _ in sizes])
    cross=[sum(row)-row[g[i]] for i,row in enumerate(d)]
    if model=='legacy':
        if k!=2 or sizes[0]!=sizes[1]:return None
        mean=F(sum(cross),n);r=tuple(F(-1 if a==0 else 1,8*sizes[0])*(v-mean) for a,v in zip(g,cross));return (r,tuple(-v for v in r))
    if model not in ('pooled','pairwise'):raise ValueError('unknown model')
    # Pooled hypothesis: every external destination gets the same share of a vertex's cross degree.
    v=[[F(0) if a==g[i] else (F(cross[i],k-1) if model=='pooled' else F(d[i][a])) for a in range(k)] for i in range(n)]
    mu=[[sum(v[i][a] for i in range(n) if g[i]==b)/sizes[b] for a in range(k)] for b in range(k)]
    c=[[v[i][a]-mu[g[i]][a] for a in range(k)] for i in range(n)]
    return mat([[(-sum(c[j]) if g[j]==a else c[j][a])/ (8*sizes[a]) for j in range(n)] for a in range(k)])

def norm(m):return max(sum(map(abs,r)) for r in m)

def inspect(case):
    sizes,edges=case['sizes'],case['edges'];r=reference(sizes,edges);preds={}
    for model in MODELS:
        p=predict(sizes,edges,model)
        preds[model]=None if p is None else {'matrix_exact':p==r,'norm_exact':norm(p)==norm(r),'commutation_correct':(norm(p)==0)==(norm(r)==0),'error_norm':str(norm(minus(p,r))),'predicted_norm':str(norm(p))}
    assert preds['pairwise']['matrix_exact']
    a=max(range(len(r)),key=lambda a:sum(map(abs,r[a])));x=tuple(F(1 if v>=0 else -1) for v in r[a]);assert max(map(abs,mv(r,x)))==norm(r)
    return {**case,'defect':strings(r),'norm':str(norm(r)),'commutes':norm(r)==0,'predictions':preds,'norm_witness':list(map(str,x))}

def aggregate(rows):
    return {m:{'exact':sum(r['predictions'][m] is not None and r['predictions'][m]['matrix_exact'] for r in rows),'norm_exact':sum(r['predictions'][m] is not None and r['predictions'][m]['norm_exact'] for r in rows),'commutation_correct':sum(r['predictions'][m] is not None and r['predictions'][m]['commutation_correct'] for r in rows),'abstain':sum(r['predictions'][m] is None for r in rows)} for m in MODELS}

def run(prior):
    # Historical identity is replayed against the actual stored report, not a fitted coefficient.
    from heterodoxia.engine import run as source_run
    cases=source_run()['cases']+prior['novitas']['new_cases']
    rows=[inspect({'id':c['id'],'sizes':[c['n']//2]*2,'edges':c['edges']}) for c in cases]
    for c,r in zip(cases,rows):
        if c['defect']!=r['defect']:raise ValueError('historical mismatch')
    return {'schema':'abductio.fixed.v1','count':len(rows),'models':aggregate(rows),'rows':rows,'scope':'four explicit candidate explanations; no autonomous hypothesis discovery'}
