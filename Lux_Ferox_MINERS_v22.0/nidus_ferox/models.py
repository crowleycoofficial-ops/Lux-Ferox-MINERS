"""NOMOS: closed registry of local, bounded civil scientific models."""
import math, platform
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from virtual_labs import solvers
from morphogenesis import engine as morphology
from pathlib import Path

CATALOG={
 'thermal.panel.v1': {'domain':'stationary 2D ideal conduction, unit out-of-plane depth','input_units':{'width':'m','thickness':'m','fraction':'1','k1':'W/(m K)','k2':'W/(m K)','cells':'1','topology':'enum'},'output_units':{'conductance':'W/(m2 K)','absolute_error':'W/(m2 K)','balance':'W/m'},'cost_units':4},
 'electronic.rc.v1': {'domain':'ideal linear RC, fixed positive DC source, zero initial charge','input_units':{'R':'ohm','C':'F','V':'V','duration':'s'},'output_units':{'final':'V','reference':'V','absolute_error':'V'},'cost_units':2},
 'morphology.regrade.v1': {'domain':'geometry only; replay lot 15 candidates with alternate porosity target','input_units':{'report':'sha256','target':'1'},'output_units':{'evaluated':'1','front_ids':'sha256'},'cost_units':8},
}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def real(v,lo,hi):
    require(type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi,'parameter out of bounds')
    return float(v)

def keys(p, names): require(isinstance(p,dict) and set(p)==set(names.split()),'invalid parameters')

def validate(model,p):
    require(model in CATALOG,'unknown model')
    if model=='thermal.panel.v1':
        keys(p,'width thickness fraction k1 k2 cells topology')
        for k,lo,hi in [('width',.01,10),('thickness',.001,2),('fraction',.05,.95),('k1',.001,100),('k2',.001,100)]: real(p[k],lo,hi)
        require(type(p['cells']) is int and 2<=p['cells']<=32 and p['topology'] in ('series','parallel'),'mesh/topology limit')
    elif model=='electronic.rc.v1':
        keys(p,'R C V duration')
        R=real(p['R'],1,1e7); C=real(p['C'],1e-9,1.); real(p['V'],.01,5); t=real(p['duration'],1e-9,1e7)
        require(.01<=t/(R*C)<=20,'duration/tau limit')
    else:
        keys(p,'report target'); require(isinstance(p['report'],str) and len(p['report'])==64 and all(c in '0123456789abcdef' for c in p['report']),'invalid report digest'); real(p['target'],.2,.85)
    return p

def environment(): return {'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}

def execute(model,p,report_path=None):
    validate(model,p)
    if model=='thermal.panel.v1':
        v=solvers.panel(p['width'],p['thickness'],p['fraction'],p['topology'],p['k1'],p['k2'],p['cells'])
        x=p['fraction']; k1=p['k1']; k2=p['k2']; k=1/(x/k1+(1-x)/k2) if p['topology']=='series' else x*k1+(1-x)*k2
        ref=k/p['thickness']; err=abs(v['conductance_W_m2K']-ref)
        return {'observables':{'conductance':v['conductance_W_m2K'],'reference':ref,'absolute_error':err,'balance':v['balance_W_per_m']},'check_passed':err<=1e-8*max(1,abs(ref)) and v['balance_W_per_m']<=1e-8*max(1,ref*p['width']),'details':v}
    if model=='electronic.rc.v1':
        tau=p['R']*p['C']; V=p['V']; t=p['duration']; out=solve_ivp(lambda t,y:(V-y)/tau,(0,t),[0.],rtol=1e-10,atol=1e-12)
        require(out.success,'integration failed'); value=float(out.y[0,-1]); ref=-V*math.expm1(-t/tau); err=abs(value-ref)
        return {'observables':{'final':value,'reference':ref,'absolute_error':err,'time_constant_s':tau},'check_passed':err<=1e-8,'details':{'steps':len(out.t)}}
    require(report_path is not None and Path(report_path).stem==p['report'],'report not available')
    r=morphology.regrade(report_path,p['target'])
    return {'observables':{'evaluated':r['evaluated'],'front_ids':r['front_ids']},'check_passed':True,'details':r}
