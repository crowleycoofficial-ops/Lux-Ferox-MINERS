"""Bounded civil indoor thermal/moisture models. SI units; no hardware control."""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from nidus_ferox import models as base

L=2.45e6 # J/kg, constant illustrative latent heat
CATALOG={
 'physical.indoor_buffer.v1': {'domain':'lumped indoor thermal/moisture buffer; linearized equilibrium, fixed ambient; not a building or humidity certification model','input_units':{'area':'m2','width':'m','thickness':'m','fraction':'1','k1':'W/(m K)','k2':'W/(m K)','topology':'enum','heat_capacity':'J/K','total_water':'kg','vapor_initial':'kg','T_initial':'degC','T_ambient':'degC','tau':'s','duration':'s','closed':'bool'},'output_units':{'G':'W/K','T_final':'degC','vapor_final':'kg','energy_residual':'J','water_residual':'kg'},'cost_units':8},
 'physical.cooling_calibration.v1': {'domain':'single lumped thermal capacity; known capacity and ambient; independent time holdout; no statistical confidence interval','input_units':{'heat_capacity':'J/K','T_initial':'degC','T_ambient':'degC','times':'s','temperatures':'degC','train_count':'1'},'output_units':{'G_fit':'W/K','train_rmse':'K','holdout_rmse':'K'},'cost_units':3},
}
require=base.require

def validate(model,p):
    require(isinstance(model,str) and model in CATALOG,'unknown model')
    base.keys(p,' '.join(CATALOG[model]['input_units']))
    r=base.real
    for k in ('T_initial','T_ambient'): r(p[k],15,35)
    r(p['heat_capacity'],1e4,1e6)
    if model=='physical.indoor_buffer.v1':
        base.validate('thermal.panel.v1',{**{k:p[k] for k in ('width','thickness','fraction','k1','k2','topology')},'cells':16})
        r(p['area'],.1,10); total=r(p['total_water'],.001,.1); r(p['vapor_initial'],0,total); r(p['tau'],60,3600); r(p['duration'],60,86400)
        require(type(p['closed']) is bool,'closed must be boolean')
        # Bounds prevent excessive numerical stiffness in this demonstrator.
        require(p['duration']/p['tau']<=240,'time scale limit')
        require(p['duration']*effective(p)*p['area']/p['thickness']/p['heat_capacity']<=240,'thermal time scale limit')
    else:
        t=p['times']; y=p['temperatures']; n=p['train_count']
        require(isinstance(t,list) and isinstance(y,list) and 8<=len(t)==len(y)<=100,'sample count')
        require(type(n) is int and 4<=n<=len(t)-3,'train/holdout split')
        for v in t: r(v,0,86400)
        for v in y: r(v,10,40)
        require(t[0]==0 and all(a<b for a,b in zip(t,t[1:])),'strictly increasing times starting at zero')
        require(abs(p['T_initial']-p['T_ambient'])>=2,'insufficient thermal excitation')
    return p

def effective(p):
    f,k1,k2=p['fraction'],p['k1'],p['k2']
    return 1/(f/k1+(1-f)/k2) if p['topology']=='series' else f*k1+(1-f)*k2

def buffer(p):
    validate('physical.indoor_buffer.v1',p)
    C=p['heat_capacity']; total=p['total_water']; tau=p['tau']; T0=p['T_initial']; m0=p['vapor_initial']; Ta=p['T_ambient']; duration=p['duration']
    # SCALA: analytically homogenized laminate compared against inherited 2D solver.
    panel=base.execute('thermal.panel.v1',{**{k:p[k] for k in ('width','thickness','fraction','k1','k2','topology')},'cells':16})
    G=effective(p)*p['area']/p['thickness']; G=0. if p['closed'] else G
    # NEXUS: sensible + latent energy. The vapor equilibrium is a toy constitutive law, not RH.
    slope=.015*total; eq=lambda T: min(total,max(0.,total/2+slope*(T-25.)))
    def rhs(t,y):
        T,m,Q=y; rate=(eq(T)-m)/tau; heat=G*(Ta-T)
        return [(heat-L*rate)/C,rate,heat]
    times=np.linspace(0,duration,101)
    def integrate(rtol):
        s=solve_ivp(rhs,(0,duration),[T0,m0,0.],t_eval=times,rtol=rtol,atol=[rtol*0.01,rtol*1e-5,rtol*.1],max_step=min(tau/3,duration/10))
        require(s.success and np.isfinite(s.y).all(),'integration failed'); return s.y
    a=integrate(1e-7); b=integrate(1e-10); T,m,Q=b; liquid=total-m
    residual=C*(T-T0)+L*(m-m0)-Q
    energy_err=float(np.max(np.abs(residual))); water_err=float(np.max(np.abs(m+liquid-total)))
    temp_diff=float(np.max(np.abs(a[0]-T))); moisture_diff=float(np.max(np.abs(a[1]-m)))
    # Closed domain analytical solution when the linear equilibrium stays inside bounds.
    ref_err=None
    if p['closed']:
        lam=(1+slope*L/C)/tau
        mstar=(total/2+slope*(T0+L*m0/C-25))/(1+slope*L/C)
        if 0<=mstar<=total:
            ref=mstar+(m0-mstar)*np.exp(-lam*times); tref=T0-L*(ref-m0)/C
            if np.all((total/2+slope*(tref-25)>=0)&(total/2+slope*(tref-25)<=total)):
                ref_err=float(np.max(np.abs(m-ref)))
    scale=max(1.,C*max(abs(T-T0)),L*total,max(abs(Q)))
    domain=bool(np.all((T>=10)&(T<=40)&(m>=-1e-12)&(m<=total+1e-12)))
    passed=bool(panel['check_passed'] and domain and energy_err<=1e-8*scale and water_err<=1e-12 and temp_diff<=1e-4 and moisture_diff<=1e-7 and (ref_err is None or ref_err<=1e-8))
    return {'observables':{'G':G,'T_final':float(T[-1]),'vapor_final':float(m[-1]),'energy_residual':energy_err,'water_residual':water_err,'temperature_convergence_K':temp_diff,'moisture_convergence_kg':moisture_diff,'closed_reference_error_kg':ref_err,'domain_passed':domain},'check_passed':passed,'details':{'effective_k':effective(p),'scale_reference':panel['observables'],'latent_heat_J_kg':L,'time_s':times.tolist(),'temperature_C':T.tolist(),'vapor_kg':m.tolist(),'liquid_kg':liquid.tolist(),'heat_in_J':Q.tolist(),'energy_residual_J':residual.tolist(),'water_balance':'liquid defined as total minus vapor; not independent validation','physical_validation':False}}

def calibration(p):
    validate('physical.cooling_calibration.v1',p)
    t=np.array(p['times']); y=np.array(p['temperatures']); n=p['train_count']; C=p['heat_capacity']; T0=p['T_initial']; Ta=p['T_ambient']
    predict=lambda G: Ta+(T0-Ta)*np.exp(-G*t/C)
    objective=lambda G: float(np.mean((predict(G)[:n]-y[:n])**2))
    result=minimize_scalar(objective,bounds=(.01,100),method='bounded',options={'xatol':1e-10})
    require(result.success and math.isfinite(result.x),'fit failed'); G=float(result.x); pred=predict(G); rmse=math.sqrt(objective(G)); hold=float(np.sqrt(np.mean((pred[n:]-y[n:])**2)))
    interior=.0101<G<99.99
    return {'observables':{'G_fit':G,'train_rmse':rmse,'holdout_rmse':hold,'interior_solution':interior},'check_passed':bool(interior and rmse<=.1 and hold<=.2),'details':{'predicted_C':pred.tolist(),'train_count':n,'holdout_count':len(t)-n,'fit_bounds_W_K':[.01,100],'thresholds_K':{'train':.1,'holdout':.2},'uncertainty':'not estimated; fixed known heat capacity and ambient','physical_validation':False}}

def execute(model,p):
    validate(model,p)
    return buffer(p) if model=='physical.indoor_buffer.v1' else calibration(p)
