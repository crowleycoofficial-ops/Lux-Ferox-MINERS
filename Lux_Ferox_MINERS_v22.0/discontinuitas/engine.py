"""Exact defect identity for balanced, unweighted undirected graph partitions."""
from fractions import Fraction as F
from morphismus.engine import mv

def inspect(c):
    n=c['n'];h=n//2;cross=[sum(i in e and e[0]//h!=e[1]//h for e in c['edges']) for i in range(n)]
    mean=F(sum(cross),n)
    row=tuple(F(-1 if i<h else 1,8*h)*(d-mean) for i,d in enumerate(cross));defect=(row,tuple(-v for v in row))
    expected=tuple(tuple(map(F,r)) for r in c['defect'])
    if defect!=expected:raise ValueError('defect identity mismatch')
    bound=sum(map(abs,row));x=tuple(F(1 if v>=0 else -1) for v in row);err=mv(defect,x)
    if max(map(abs,err))!=bound:raise ValueError('norm witness mismatch')
    return {'id':c['id'],'cross_degrees':cross,'mean_cross_degree':str(mean),'defect':[list(map(str,r)) for r in defect],'commutes':bound==0,'induced_infinity_norm':str(bound),'unit_box_witness':list(map(str,x)),'witness_error':list(map(str,err))}

def run(old,new):
    rows=[inspect(c) for c in old+new]
    return {'schema':'discontinuitas.fixed.v1','historical_count':len(old),'extension_count':len(new),'exact_defects':len(rows),'commuting':sum(r['commutes'] for r in rows),'max_norm':str(max(F(r['induced_infinity_norm']) for r in rows)),'rows':rows,'scope':'balanced two-block simple undirected graphs, fixed A=I-L/8; induced infinity norm is a one-step defect, not multi-step error or physical validation','residues':[{'kind':'representation_collision','detail':'Global degree summaries and aggregate cross-edge counts can identify cases with opposite commutation.'},{'kind':'lookup_limit','detail':'Historical unanimity cannot certify an unseen graph.'},{'kind':'scope_limit','detail':'Exact defect identity does not establish a general theory of scientific revolutions.'}]}
