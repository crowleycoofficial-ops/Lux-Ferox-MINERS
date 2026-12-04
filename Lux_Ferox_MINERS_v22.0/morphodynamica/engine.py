"""Fixed nine-cell passive heat diffusion examples, no external systems."""
import numpy as np
from fractions import Fraction
from reticulum.engine import ReticulumWorld
from nidus_ferox.engine import sha, branch_name, require

MODEL = 'morphodynamica.passive.v1'
TOPOLOGIES = ('path', 'ring', 'grid', 'three_rows')
PROFILES = ('gradient', 'uniform')
N = 9
DENOM = 8
STEPS = 32


def edges(topology):
    require(isinstance(topology,str) and topology in TOPOLOGIES, 'unknown fixed topology')
    if topology == 'path': return [(i,i+1) for i in range(8)]
    if topology == 'ring': return [(i,i+1) for i in range(8)]+[(0,8)]
    rows = [(i,i+1) for i in range(9) if i%3!=2]
    return rows+([(i,i+3) for i in range(6)] if topology=='grid' else [])


def validate(p):
    require(isinstance(p,dict) and set(p)=={'topology','profile'},'invalid parameters')
    require(isinstance(p['topology'],str) and p['topology'] in TOPOLOGIES,'unknown topology')
    require(isinstance(p['profile'],str) and p['profile'] in PROFILES,'unknown profile')
    return dict(p)


def run(parameters):
    p=validate(parameters); links=edges(p['topology']); A=np.zeros((N,N),dtype=np.int64)
    for i,j in links: A[i,j]=A[j,i]=1
    degree=A.sum(axis=1); L=np.diag(degree)-A; M=DENOM*np.eye(N,dtype=np.int64)-L
    spectrum=np.linalg.eigvalsh(L.astype(float)); spectrum=[round(float(max(0,x)),10) for x in spectrum]
    initial=list(range(N)) if p['profile']=='gradient' else [4]*N
    numer=initial.copy(); denom=1; total=sum(initial); history=[]
    for t in range(STEPS+1):
        require(sum(numer)==total*denom,'conservation failure')
        require(all(min(initial)*denom<=x<=max(initial)*denom for x in numer),'maximum principle failure')
        v=[float(Fraction(x,denom)) for x in numer]; variance=Fraction(sum((N*x-total*denom)**2 for x in numer),N**3*denom**2)
        history.append({'step':t,'excess_temperature_K':v,'numerators':[str(x) for x in numer],'denominator':str(denom),'variance_K2':float(variance),'energy_residual_J':0})
        if t<STEPS:
            numer=[sum(int(M[i,j])*numer[j] for j in range(N)) for i in range(N)]; denom*=DENOM
    # Independent floating-point evaluation of the same discrete operator.
    ref=np.linalg.matrix_power(M.astype(float)/DENOM,STEPS)@np.array(initial,dtype=float)
    error=float(np.max(np.abs(ref-np.array(history[-1]['excess_temperature_K']))))
    require(error<1e-10,'independent matrix check failed')
    require(all(b['variance_K2']<=a['variance_K2']+1e-14 for a,b in zip(history,history[1:])),'variance increased')
    residues=[]
    if spectrum.count(0.0)>1: residues.append({'kind':'DISCONNECTED_REFERENCE','note':'Separate insulated sample rows retain distinct means.'})
    return {'schema':'morphodynamica.report.v1','model':MODEL,'parameters':p,'model_scope':'nine identical ideal cells; 1 J/K per cell; 1 s step; 0.125 W/K per edge; insulated boundary; explicit Euler','physical_validation':False,'edges':[list(e) for e in links],'laplacian':L.tolist(),'spectrum':spectrum,'components':spectrum.count(0.0),'initial_excess_energy_J':total,'history':history,'matrix_check_max_error_K':round(error,14),'residues':residues,'metrics':{'nodes':N,'edges':len(links),'initial_variance_K2':history[0]['variance_K2'],'final_variance_K2':history[-1]['variance_K2'],'final_range_K':max(history[-1]['excess_temperature_K'])-min(history[-1]['excess_temperature_K']),'energy_residual_J':0}}


class MorphodynamicaWorld(ReticulumWorld):
    def run_morphodynamica(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='morphodynamica:'+sha({'model':MODEL,'parameters':p}); cost=STEPS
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

    def verify_morphodynamica(self):
        result=self.verify_reticulum(); seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('morphodynamica:'): continue
                    r=self.get(c,rid); p=validate(r['parameters'])
                    require(slot=='morphodynamica:'+sha({'model':MODEL,'parameters':p}),'slot mismatch')
                    if rid not in seen: require(r==run(p),'report replay mismatch'); seen.add(rid)
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'morphodynamica_reports':len(seen),'morphodynamica_replay':'PASS'}
