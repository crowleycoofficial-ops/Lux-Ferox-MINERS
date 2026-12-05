"""Saturation experiment following the linear instability found in lot 40."""
import numpy as np
from morphospatia.engine import initial,step,modes,N,DT,rhs
from nidus_ferox.engine import require,sha,branch_name

MODEL='morphostasis.periodic_cubic.v1'
P={'suite':'fixed_spatial_saturation_v1'}
T=40
D=(.05,1.)
PROFILES=('uniform','mode2','mode3','mode4','mixed','mixed_shift')
def validate(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    return dict(p)

def specimen(n,profile):
    require(n in (24,48) and profile in PROFILES,'invalid fixed specimen')
    if profile=='mode4':
        x=2*np.pi*np.arange(n)/n
        return np.stack((.01*np.cos(4*x),np.zeros(n)))
    if profile=='mixed_shift':return np.roll(initial(n,'mixed'),n//6,axis=1)
    return initial(n,profile)

def simulate(profile,n=N,h=DT,nonlinear=True,d=D):
    require(n in (24,48) and (n,h) in ((24,.02),(24,.01),(48,.01),(48,.005)),'invalid fixed resolution')
    require(type(nonlinear) is bool and d in (D,(.05,.05)),'invalid fixed configuration')
    s=specimen(n,profile);history=[];max_abs=0.
    for k in range(round(T/h)+1):
        if k%round(2/h)==0:
            amp=modes(s)
            history.append({'time':k*h,'rms':float(np.sqrt(np.mean(s[0]**2))),
                            'mode_amplitudes':amp,'max_abs':float(np.max(np.abs(s)))})
        max_abs=max(max_abs,float(np.max(np.abs(s))))
        if k<round(T/h):s=step(s,d,h,nonlinear)
    require(np.isfinite(s).all(),'nonfinite state')
    amp=modes(s)
    return {'profile':profile,'n':n,'dt':h,'diffusion':list(d),'nonlinear':nonlinear,
        'history':history,'final':s.tolist(),'max_abs':max_abs,'final_rms':history[-1]['rms'],
        'dominant_nonzero_mode':int(np.argmax(amp[1:])+1),'dominant_amplitude':max(amp[1:]),
        'final_rhs_max':float(np.max(np.abs(rhs(s,d,nonlinear))))}

def run(p):
    p=validate(p)
    rows=[simulate(x) for x in PROFILES]+[simulate('mixed',nonlinear=False),simulate('mixed',d=(.05,.05))]
    mixed=rows[4];shift=rows[5]
    equiv=float(np.max(np.abs(np.roll(np.asarray(mixed['final']),N//6,axis=1)-np.asarray(shift['final']))))
    return {'schema':'morphostasis.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
        'duration':T,'experiments':rows,'metrics':{'experiments':len(rows),'translation_error':equiv,
        'linear_mixed_rms':rows[6]['final_rms'],'nonlinear_mixed_rms':mixed['final_rms'],
        'equal_diffusion_mixed_rms':rows[7]['final_rms']},
        'residues':[{'kind':'FINITE_TIME','note':'Bounded numerical amplitudes over 40 time units, not a proof of global attractors.'},
                    {'kind':'SCOPE','note':'Cubic term is an abstract mathematical saturation, not a chemical or material model.'}]}


from morphospatia.engine import MorphospatiaWorld

class MorphostasisWorld(MorphospatiaWorld):
    def run_morphostasis(self,branch,expected,parameters):
        p=validate(parameters);branch=branch_name(branch);slot='morphostasis:'+sha({'model':MODEL,'parameters':p})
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

    def verify_morphostasis(self):
        result=self.verify_morphospatia();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('morphostasis:'):continue
                    r=self.get(c,rid);require(slot=='morphostasis:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'morphostasis_reports':len(seen),'morphostasis_replay':'PASS'}
