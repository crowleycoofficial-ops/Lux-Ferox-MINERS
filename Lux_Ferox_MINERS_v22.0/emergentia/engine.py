"""Bounded offline normal-form laboratory, dimensionless mathematical examples."""
import math
from synthesis.engine import SynthesisWorld
from nidus_ferox.engine import require,sha,branch_name

MODEL='emergentia.normal_forms.v1'
P={'suite':'fixed_normal_forms_v1'}
MUS=(-1,0,1)
DT=0.05
STEPS=400


def validate(p):
    require(isinstance(p,dict) and p==P,'invalid fixed suite')
    return dict(p)


def radial(r0,mu,t):
    """Exact amplitude of r'=mu*r-r^3; nonnegative initial amplitude."""
    if r0==0:return 0.0
    if mu==0:return r0/math.sqrt(1+2*r0*r0*t)
    return r0*math.exp(mu*t)/math.sqrt(1+r0*r0*math.expm1(2*mu*t)/mu)


def reference(initial,mu,omega,t):
    r0=math.hypot(*initial)
    if not r0:return (0.,0.)
    scale=radial(r0,mu,t)/r0
    c,s=math.cos(omega*t),math.sin(omega*t)
    x,y=initial
    return (scale*(x*c-y*s),scale*(x*s+y*c))


def derivative(state,mu,omega):
    x,y=state; a=mu-x*x-y*y
    return (a*x-omega*y,a*y+omega*x)


def rk4(state,mu,omega,h):
    def add(a,b,f):return tuple(x+f*y for x,y in zip(a,b))
    k1=derivative(state,mu,omega)
    k2=derivative(add(state,k1,h/2),mu,omega)
    k3=derivative(add(state,k2,h/2),mu,omega)
    k4=derivative(add(state,k3,h),mu,omega)
    return tuple(x+h*(a+2*b+2*c+d)/6 for x,a,b,c,d in zip(state,k1,k2,k3,k4))


def simulate(family,mu,initial,omega=0):
    require(type(mu) is int and mu in MUS,'unknown mu')
    require(family in ('pitchfork','planar'),'unknown family')
    require(type(omega) is int and omega in (0,1),'unknown omega')
    require(isinstance(initial,tuple) and initial in ((-.25,0.),(0.,0.),(.25,0.)),'unknown initial')
    require(family!='pitchfork' or omega==0,'scalar rotation invalid')
    require(family!='planar' or initial in ((0.,0.),(.25,0.)),'unknown planar initial')
    state=initial; history=[]; error=0.; max_r=0.; phase=0.; previous=None
    for k in range(STEPS+1):
        t=k*DT; exact=reference(initial,mu,omega,t)
        r=math.hypot(*state); max_r=max(max_r,r)
        error=max(error,math.dist(state,exact))
        if r>0:
            angle=math.atan2(state[1],state[0])
            if previous is not None:phase+=math.atan2(math.sin(angle-previous),math.cos(angle-previous))
            previous=angle
        if k%20==0:history.append({'time':k//20,'state':list(state),'reference':list(exact),'radius':r})
        if k<STEPS:state=rk4(state,mu,omega,DT)
    require(error<2e-6,'reference mismatch')
    require(max_r<=1+1e-10,'unexpected radius')
    # Stability is a property of the specified vector field, not inferred from a finite trace.
    if mu<0:regime='origin_asymptotically_stable'
    elif mu==0:regime='origin_nonlinearly_asymptotically_stable_nonhyperbolic'
    elif family=='pitchfork':regime='two_stable_equilibria_origin_unstable'
    elif omega==0:regime='circle_of_equilibria_origin_unstable'
    else:regime='stable_periodic_orbit_origin_unstable'
    return {'family':family,'mu':mu,'omega':omega,'initial':list(initial),'regime':regime,'history':history,
            'metrics':{'final_state':list(state),'final_radius':math.hypot(*state),'max_radius':max_r,
                       'max_reference_error':error,'unwrapped_phase_rad':phase,
                       'turns':phase/(2*math.pi),'asymptotic_radius_nonzero_initial':1 if mu>0 else 0,
                       'origin_invariant':initial==(0.,0.) and state==(0.,0.)}}


def run(parameters):
    p=validate(parameters)
    rows=[simulate('pitchfork',m,(x,0.)) for m in MUS for x in (-.25,0.,.25)]
    rows += [simulate('planar',m,(.25,0.),w) for m in MUS for w in (0,1)]
    rows += [simulate('planar',1,(0.,0.),1)]
    return {'schema':'emergentia.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
            'units':'dimensionless','method':'classical RK4','dt':DT,'steps':STEPS,
            'equations':{'pitchfork':'x_dot=mu*x-x^3','planar':'x_dot=(mu-x^2-y^2)*x-omega*y; y_dot=(mu-x^2-y^2)*y+omega*x'},
            'experiments':rows,'metrics':{'experiments':len(rows),'transitions':len(rows)*STEPS,
            'reference_checks':len(rows)*(STEPS+1),'max_reference_error':max(r['metrics']['max_reference_error'] for r in rows)},
            'residues':[{'kind':'INVARIANT_ORIGIN','family':r['family'],'mu':r['mu'],'omega':r['omega']} for r in rows if r['mu']>0 and r['metrics']['origin_invariant']]+[
            {'kind':'SCOPE','note':'Fixed dimensionless normal forms, no spatial patterns, stochastic perturbation, automatic bifurcation discovery or physical validation. Analytic reference evaluated in floating point.'}]}


class EmergentiaWorld(SynthesisWorld):
    def run_emergentia(self,branch,expected,parameters):
        p=validate(parameters);branch=branch_name(branch);slot='emergentia:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot];require(self.get(c,rid)==run(p),'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            r=run(p);rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}

    def verify_emergentia(self):
        result=self.verify_synthesis();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('emergentia:'):continue
                    r=self.get(c,rid);require(slot=='emergentia:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'emergentia_reports':len(seen),'emergentia_replay':'PASS'}
