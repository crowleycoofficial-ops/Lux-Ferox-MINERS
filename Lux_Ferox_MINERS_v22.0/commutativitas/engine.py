"""Compare exact commuting maps and finite accidental agreements."""
from morphismus.engine import *
def run():
    rows=[]
    for graph,partition in CASES:
        d,l,s,p,a,b=operators(graph,partition);m=inspect(graph,partition)
        for profile,v in PROFILES.items():
            v=tuple(map(F,v));errors=[]
            for k in (1,8):
                fine=mv(p,step(a,v,k));coarse=step(b,mv(p,v),k);err=norm(tuple(x-y for x,y in zip(fine,coarse)))
                assert not m['commutes'] or err==0
                errors.append(str(err))
            rows.append({'graph':graph,'partition':partition,'profile':profile,'commutes':m['commutes'],'errors':errors,'accidental_agreement':not m['commutes'] and all(F(x)==0 for x in errors)})
    return {'schema':'commutativitas.fixed.v1','cases':rows,'trajectory_checks':2*len(rows),'nonzero_checks':sum(F(e)>0 for r in rows for e in r['errors']),'accidental_agreements':sum(r['accidental_agreement'] for r in rows),'residues':[{'kind':'noncommuting_projection','graph':r['graph'],'partition':r['partition'],'witness':r['witness']} for r in map(lambda c:inspect(*c),CASES) if not r['commutes']]+[{'kind':'nonintegrable_edge_circulation','source':'dualitas'},{'kind':'finite_agreement_not_identity'}],'physical_validation':False}
