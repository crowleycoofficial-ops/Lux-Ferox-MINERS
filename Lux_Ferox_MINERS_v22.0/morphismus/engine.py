"""Exact rectangular maps on a fixed four-vertex mathematical corpus."""
from fractions import Fraction as F
from itertools import product
GRAPHS={'cycle':((0,1),(1,2),(2,3),(0,3)), 'path':((0,1),(1,2),(2,3)), 'complete':tuple((i,j) for i in range(4) for j in range(i+1,4)), 'matching':((0,1),(2,3))}
PARTITIONS={'adjacent':((0,1),(2,3)), 'alternating':((0,2),(1,3)), 'ends':((0,3),(1,2))}
PROFILES={'uniform':(4,4,4,4),'gradient':(0,2,4,6),'alternating':(0,8,0,8),'impulse':(8,0,0,0)}
CASES=tuple(product(GRAPHS,PARTITIONS))
def mat(rows):return tuple(tuple(map(F,r)) for r in rows)
def transpose(a):return tuple(zip(*a))
def mm(a,b):return tuple(tuple(sum(x*y for x,y in zip(r,c)) for c in transpose(b)) for r in a)
def mv(a,v):return tuple(sum(x*y for x,y in zip(r,v)) for r in a)
def minus(a,b):return tuple(tuple(x-y for x,y in zip(r,s)) for r,s in zip(a,b))
def eye(n):return mat([[int(i==j) for j in range(n)] for i in range(n)])
def scale(a,s):return tuple(tuple(x*s for x in r) for r in a)
def zero(a):return all(x==0 for r in a for x in r)
def strings(a):return [list(map(str,r)) for r in a]
def norm(v):return max(map(abs,v),default=F(0))
def step(a,v,n):
    for _ in range(n):v=mv(a,v)
    return v
def operators(graph,partition):
    edges=GRAPHS[graph];groups=PARTITIONS[partition]
    d=mat([[int(j==b)-int(j==a) for j in range(4)] for a,b in edges]);l=mm(transpose(d),d)
    s=mat([[int(i in group) for group in groups] for i in range(4)])
    p=scale(transpose(s),F(1,2));a=minus(eye(4),scale(l,F(1,8)));b=mm(mm(p,a),s)
    return d,l,s,p,a,b

def inspect(graph,partition):
    d,l,s,p,a,b=operators(graph,partition)
    defect=minus(mm(p,a),mm(b,p));lift_defect=minus(mm(a,s),mm(s,b));witness=None
    for j in range(4):
        x=tuple(F(i==j) for i in range(4));err=mv(defect,x)
        if any(err):witness={'basis_index':j,'defect':list(map(str,err))};break
    assert mm(p,s)==eye(2) and zero(defect)==zero(lift_defect)
    return {'graph':graph,'partition':partition,'projection':strings(p),'lift':strings(s),'fine':strings(a),'coarse':strings(b),'defect':strings(defect),'commutes':zero(defect),'witness':witness}
def run():
    rows=[inspect(*c) for c in CASES]
    return {'schema':'morphismus.fixed.v1','cases':rows,'exact_maps':sum(r['commutes'] for r in rows),'noncommuting_maps':sum(not r['commutes'] for r in rows),'physical_validation':False}
