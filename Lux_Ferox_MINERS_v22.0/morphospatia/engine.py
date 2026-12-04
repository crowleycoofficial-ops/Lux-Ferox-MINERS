"""Fixed periodic two-field mathematical laboratory. No physical species or hardware."""
import math
import numpy as np
from scipy.linalg import expm
from emergentia.engine import EmergentiaWorld
from nidus_ferox.engine import require,sha,branch_name

MODEL='morphospatia.periodic_linear.v1'
P={'suite':'fixed_spatial_linear_v1'}
A=np.array([[1.,-2.],[2.,-3.]])
N=24
DT=.02
T=20
PROFILES=('uniform','mode2','mode3','mixed')
def validate(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    return dict(p)

def initial(n,profile):
    require(n in (24,48) and profile in PROFILES,'invalid fixed specimen')
    x=2*np.pi*np.arange(n)/n
    if profile=='uniform':v=np.ones(n)*.01
    elif profile=='mode2':v=.01*np.cos(2*x)
    elif profile=='mode3':v=.01*np.cos(3*x)
    else:v=.01*(np.cos(2*x)+np.cos(3*x))
    return np.stack((v,np.zeros(n)))

def rhs(s,d,nonlinear=False):
    dx=2*np.pi/s.shape[1]
    lap=(np.roll(s,1,axis=1)+np.roll(s,-1,axis=1)-2*s)/dx**2
    r=A@s+np.asarray(d)[:,None]*lap
    if nonlinear:r[0]-=s[0]**3
    return r

def step(s,d,h,nonlinear=False):
    a=rhs(s,d,nonlinear);b=rhs(s+h*a/2,d,nonlinear)
    c=rhs(s+h*b/2,d,nonlinear);e=rhs(s+h*c,d,nonlinear)
    return s+h*(a+2*b+2*c+e)/6

def spectrum(n,d):
    q=4*np.sin(np.pi*np.arange(n//2+1)/n)**2/(2*np.pi/n)**2
    return [{'mode':i,'q':float(x),'growth':float(max(np.linalg.eigvals(A-np.diag(d)*x).real))}
            for i,x in enumerate(q)]

def exact(s,d,t):
    n=s.shape[1];f=np.fft.rfft(s,axis=1)
    for k in range(f.shape[1]):
        q=4*math.sin(math.pi*k/n)**2/(2*math.pi/n)**2
        f[:,k]=expm((A-np.diag(d)*q)*t)@f[:,k]
    return np.fft.irfft(f,n=n,axis=1)

def modes(s):
    f=np.abs(np.fft.rfft(s[0]))*2/s.shape[1]
    f[0]/=2;f[-1]/=2
    return f.tolist()

def simulate(profile,d):
    require(profile in PROFILES and d in ((.05,1.),(.05,.05)),'invalid fixed specimen')
    s=initial(N,profile);start=s.copy();history=[];err=0.
    for k in range(round(T/DT)+1):
        if k%50==0:
            ref=exact(start,d,k*DT);err=max(err,float(np.max(np.abs(s-ref))))
            history.append({'time':k*DT,'mode_amplitudes':modes(s),'rms':float(np.sqrt(np.mean(s[0]**2)))})
        if k<round(T/DT):s=step(s,d,DT)
    require(np.isfinite(s).all() and err<1e-6,'linear numerical mismatch')
    return {'profile':profile,'diffusion':list(d),'history':history,'final':s.tolist(),
            'max_sampled_error':err,'spectrum':spectrum(N,d)}

def run(p):
    p=validate(p);rows=[simulate(x,d) for d in ((.05,1.),(.05,.05)) for x in PROFILES]
    return {'schema':'morphospatia.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
        'n':N,'dt':DT,'duration':T,'experiments':rows,
        'metrics':{'experiments':len(rows),'max_sampled_error':max(r['max_sampled_error'] for r in rows),
                   'unstable_modes_differential':[r['mode'] for r in rows[0]['spectrum'] if r['growth']>0],
                   'unstable_modes_equal':[r['mode'] for r in rows[-1]['spectrum'] if r['growth']>0]},
        'residues':[{'kind':'LINEAR_NO_SATURATION','note':'Growth of perturbations is not a bounded mature pattern.'},
                    {'kind':'SCOPE','note':'Fixed dimensionless periodic lattice; no real chemistry or physical validation.'}]}


from emergentia.engine import EmergentiaWorld

class MorphospatiaWorld(EmergentiaWorld):
    def run_morphospatia(self,branch,expected,parameters):
        p=validate(parameters);branch=branch_name(branch);slot='morphospatia:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot];r=self.get(c,rid)
                require(sha(r)==rid and r['parameters']==p and r['model']==MODEL,'stored report mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
        r=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE')
            require(self.state(c,expected)==s,'state changed')
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}

    def verify_morphospatia(self):
        result=self.verify_emergentia();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('morphospatia:'):continue
                    r=self.get(c,rid);require(slot=='morphospatia:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'morphospatia_reports':len(seen),'morphospatia_replay':'PASS'}
