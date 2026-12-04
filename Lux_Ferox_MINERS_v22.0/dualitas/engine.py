"""Node/edge gradient dual representation on fixed graphs; no physical actuation."""
from morphismus.engine import *
def run():
    rows=[]
    for graph in GRAPHS:
        d,l,s,p,a,b=operators(graph,'adjacent');e=minus(eye(len(d)),scale(mm(d,transpose(d)),F(1,8)))
        assert mm(d,a)==mm(e,d)
        for profile,v in PROFILES.items():
            v=tuple(map(F,v));g=mv(d,v);pairs=[]
            for k in (0,1,8):
                x=step(a,v,k);y=step(e,g,k);assert mv(d,x)==y
                pairs.append({'step':k,'gradient':list(map(str,y)),'quadratic':str(sum(t*t for t in y))})
            assert all(F(q['quadratic'])>=F(r['quadratic']) for q,r in zip(pairs,pairs[1:]))
            rows.append({'graph':graph,'profile':profile,'checks':pairs})
    # Cycle oriented 0->1->2->3, 0->3. A nonzero circulation cannot be a gradient.
    d,*_=operators('cycle','adjacent');cycle=mat([[1,1,1,-1]])
    assert zero(mm(cycle,d));w=(F(1),F(1),F(1),F(-1));assert mv(cycle,w)==(F(4),)
    return {'schema':'dualitas.fixed.v1','cases':rows,'exact_checks':sum(len(r['checks']) for r in rows),'cycle_counterexample':{'edge_values':list(map(str,w)),'circulation':'4'},'constant_kernel':True,'physical_validation':False}
