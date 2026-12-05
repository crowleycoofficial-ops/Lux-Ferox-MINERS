"""Bounded offline coarse-graining of the nine-cell passive thermal samples."""
from fractions import Fraction as F
from morphodynamica import engine as fine
from nidus_ferox.engine import require, sha, branch_name

MODEL='multiscala.passive.v1'
SCALES=('cells','triplets','whole')
TOL=F(1,10) # declared illustrative error tolerance, not physical validation


def validate(p):
    require(isinstance(p,dict) and set(p)=={'topology','profile','scale'},'invalid parameters')
    fine.validate({k:p[k] for k in ('topology','profile')})
    require(isinstance(p['scale'],str) and p['scale'] in SCALES,'invalid scale')
    return dict(p)


def groups(scale):
    require(scale in SCALES,'invalid scale')
    return {'cells':[[i] for i in range(9)],'triplets':[list(range(i,i+3)) for i in (0,3,6)],'whole':[list(range(9))]}[scale]


def encode(x):
    return [str(x.numerator),str(x.denominator)]


def run(parameters):
    p=validate(parameters); source=fine.run({k:p[k] for k in ('topology','profile')})
    g=groups(p['scale']); n=len(g); sizes=list(map(len,g)); owner={i:a for a,items in enumerate(g) for i in items}
    edges={}
    for i,j in source['edges']:
        a,b=owner[i],owner[j]
        if a!=b:
            key=tuple(sorted((a,b))); edges[key]=edges.get(key,0)+1
    # C_a = number of cells J/K; G_ab = crossing edge count / 8 W/K.
    # The closure assumes all cells inside each group have identical temperature.
    m=[[F(int(a==b)) for b in range(n)] for a in range(n)]
    for (a,b),count in edges.items():
        for u,v in ((a,b),(b,a)):
            w=F(count,8*sizes[u]); m[u][u]-=w; m[u][v]+=w
    require(all(sum(row)==1 and min(row)>=0 for row in m),'nonconvex coarse transition')
    require(all(sum(sizes[a]*m[a][b] for a in range(n))==sizes[b] for b in range(n)),'weighted conservation failure')
    # Exact closure test: each fine cell in a group must have identical counts of links to every other group.
    adj=[[] for _ in range(9)]
    for i,j in source['edges']: adj[i].append(j); adj[j].append(i)
    closure=all(len({tuple(sum(owner[j]==b for j in adj[i]) for b in range(n) if b!=a) for i in items})==1 for a,items in enumerate(g))
    initial=[F(x) for x in source['history'][0]['excess_temperature_K']]
    current=[sum(initial[i] for i in items)/len(items) for items in g]; total=sum(initial); history=[]
    max_mean=F(0); max_cell=F(0); first_failure=None
    for t,ref in enumerate(source['history']):
        exact=[F(int(x),int(ref['denominator'])) for x in ref['numerators']]
        ref_means=[sum(exact[i] for i in items)/len(items) for items in g]
        reconstructed=[current[owner[i]] for i in range(9)]
        mean_err=max(abs(a-b) for a,b in zip(current,ref_means)); cell_err=max(abs(a-b) for a,b in zip(reconstructed,exact))
        max_mean=max(max_mean,mean_err); max_cell=max(max_cell,cell_err)
        if first_failure is None and cell_err>TOL: first_failure=t
        require(sum(x*c for x,c in zip(current,sizes))==total,'energy failure')
        require(all(min(initial)<=x<=max(initial) for x in current),'maximum principle failure')
        history.append({'step':t,'coarse_temperature_K':[encode(x) for x in current],'reference_group_means_K':[encode(x) for x in ref_means],'group_error_max_K':float(mean_err),'cell_error_max_K':float(cell_err),'energy_residual_J':0})
        if t<fine.STEPS:
            current=[sum(w*x for w,x in zip(row,current)) for row in m]
    if closure: require(max_mean==0,'exact closure violated')
    residues=[]
    if not closure: residues.append({'kind':'NONEXACT_CLOSURE','note':'Group-average evolution may differ from the fine model.'})
    if first_failure is not None: residues.append({'kind':'LOCAL_DETAIL_LOSS','first_step':first_failure,'max_cell_error_K':float(max_cell),'tolerance_K':float(TOL)})
    return {'schema':'multiscala.report.v1','model':MODEL,'parameters':p,'source_sha256':sha(source),'source_report':source,'groups':g,'group_capacities_J_K':sizes,'crossing_edges':[{'groups':list(k),'conductance_W_K':encode(F(v,8))} for k,v in sorted(edges.items())],'operator':[[encode(x) for x in row] for row in m],'exact_group_closure':closure,'physical_validation':False,'history':history,'residues':residues,'metrics':{'fine_dof':9,'coarse_dof':n,'coarse_dense_terms_per_step':n*n,'fine_dense_terms_per_step':81,'max_group_error_K':float(max_mean),'max_cell_error_K':float(max_cell),'final_cell_error_K':history[-1]['cell_error_max_K'],'first_cell_tolerance_failure_step':first_failure,'cell_tolerance_K':float(TOL),'energy_residual_J':0}}


class MultiscalaWorld(fine.MorphodynamicaWorld):
    def run_multiscala(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='multiscala:'+sha({'model':MODEL,'parameters':p}); cost=fine.STEPS
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'report mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
            report=run(p); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1
            head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':cost}

    def verify_multiscala(self):
        result=self.verify_morphodynamica(); seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('multiscala:'): continue
                    r=self.get(c,rid); p=validate(r['parameters'])
                    require(slot=='multiscala:'+sha({'model':MODEL,'parameters':p}),'slot mismatch')
                    if rid not in seen: require(r==run(p),'report replay mismatch'); seen.add(rid)
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'multiscala_reports':len(seen),'multiscala_replay':'PASS'}
