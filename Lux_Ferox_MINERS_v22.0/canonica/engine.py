"""Canonical coordinates for the fixed 42 passive diffusion fixtures; not graph isomorphism search."""
from fractions import Fraction as F
from combinatoria_scientifica import engine as old
from nidus_ferox.engine import sha

DOMAINS={
    'thermal':{'capacity':F(1),'coupling':F(1,8),'dt':F(1),'scale':F(1),'unit':'K','conserved_unit':'J','quadratic_unit':'J K'},
    'electric_rc':{'capacity':F(2),'coupling':F(1,2),'dt':F(1,2),'scale':F(3,2),'unit':'V','conserved_unit':'C','quadratic_unit':'J'},
    'mechanical_dashpot':{'capacity':F(4),'coupling':F(1,4),'dt':F(2),'scale':F(1,4),'unit':'m/s','conserved_unit':'kg m/s','quadratic_unit':'J'},
}
CASES=old.CASES
STEPS=8

def specimen(name,profile,domain):
    if domain not in DOMAINS or (name,profile) not in CASES:raise ValueError('outside fixed corpus')
    v,e=old.specimen(name,profile);n=len(v);d=DOMAINS[domain]
    # p[i] = physical index corresponding to canonical i.
    p=tuple(range(n)) if domain=='thermal' else tuple(reversed(range(n))) if domain=='electric_rc' else tuple((i+1)%n for i in range(n))
    x=[F(0)]*n
    for i,j in enumerate(p):x[j]=d['scale']*v[i]
    return {**d,'domain':domain,'geometry':name,'profile':profile,'p':p,'x':tuple(x),'edges':tuple((p[i],p[j]) for i,j in e),'forcing':F(0),'steps':STEPS}

def canonical(s):
    n=len(s['x']);p=s['p']
    if sorted(p)!=list(range(n)) or s['scale']<=0 or s['capacity']<=0 or s['coupling']<=0 or s['dt']<=0:raise ValueError('invalid coordinate map')
    if s['forcing']!=0 or s['steps']!=STEPS:raise ValueError('outside unforced horizon')
    inv={j:i for i,j in enumerate(p)}
    edges=sorted(tuple(sorted((inv[i],inv[j]))) for i,j in s['edges'])
    if len(set(edges))!=len(edges) or any(i==j for i,j in edges):raise ValueError('invalid links')
    step=s['dt']*s['coupling']/s['capacity']
    return {'schema':'canonica.passive.v1','n':n,'edges':[list(e) for e in edges],'step':str(step),'steps':s['steps'],'initial':[str(s['x'][i]/s['scale']) for i in p]}

def restore(s,y):
    x=[F(0)]*len(y)
    for i,j in enumerate(s['p']):x[j]=s['scale']*y[i]
    return tuple(x)

def run():
    rows=[]
    for n,p in CASES:
        fixtures=[specimen(n,p,d) for d in DOMAINS];keys=[sha(canonical(s)) for s in fixtures]
        if len(set(keys))!=1:raise AssertionError('canonical mismatch')
        rows.append({'geometry':n,'profile':p,'canonical_id':keys[0],'canonical':canonical(fixtures[0]),'domains':[{k:str(s[k]) for k in ('domain','capacity','coupling','dt','scale','unit')} for s in fixtures]})
    s=specimen('ring_8','alternating','electric_rc');key=canonical(s)
    controls={}
    for label,changed in [('step',{**s,'dt':s['dt']*2}),('topology',{**s,'edges':s['edges'][:-1]}),('initial',{**s,'x':(s['x'][0]+1,*s['x'][1:])}),('forcing',{**s,'forcing':F(1)})]:
        try:controls[label]=canonical(changed)!=key
        except ValueError:controls[label]=True
    assert all(controls.values())
    return {'schema':'canonica.fixed.v1','cases':rows,'canonical_count':len(set(r['canonical_id'] for r in rows)),'negative_controls':controls,'scope':'42 known coordinate maps, not canonical labelling of arbitrary graphs','physical_validation':False}
