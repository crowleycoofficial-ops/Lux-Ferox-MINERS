"""Predetermined labelled graph holdout; no external data or execution."""
from itertools import combinations
from random import Random
from abductio.engine import inspect,aggregate,geometry

def corpus():
    out=[]
    for sizes,limit in [((2,3),64),((2,2,2),128),((1,2,3),128),((4,4),64)]:
        n=sum(sizes);g,_=geometry(sizes,());edges=[e for e in combinations(range(n),2) if g[e[0]]!=g[e[1]]];total=1<<len(edges)
        masks=list(range(total)) if limit==total else sorted({0,total-1,*Random(129+n+len(sizes)).sample(range(1,total-1),limit-2)})
        for mask in masks:
            out.append({'id':f'{"-".join(map(str,sizes))}:{mask}','sizes':list(sizes),'edges':[list(e) for i,e in enumerate(edges) if mask>>i&1]})
    return out

def run():
    rows=[inspect(c) for c in corpus()];groups={}
    for row in rows:groups.setdefault('-'.join(map(str,row['sizes'])),[]).append(row)
    return {'schema':'praedictio.fixed.v1','count':len(rows),'models':aggregate(rows),'groups':{k:{'count':len(v),'commuting':sum(r['commutes'] for r in v),'models':aggregate(v)} for k,v in groups.items()},'rows':rows,'residues':[{'kind':'pooled_model_failure','detail':'Total cross-degree can erase destination-specific information.'},{'kind':'scope_limit','detail':'Labelled synthetic graphs; no independence or physical validation claimed.'},{'kind':'historical_underdetermination','detail':'Two-block experiments cannot distinguish pooled and pairwise explanations.'}]}
