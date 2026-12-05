"""Fixed mathematical laboratory: spectral grid checks and sampled interpolation."""
import numpy as np
from morphospatia.engine import spectrum
from morphostasis.engine import simulate,D
from spatial_veritas.engine import continuum_spectrum
from nidus_ferox.engine import require,sha

P={'suite':'fixed_adaptive_visual_fields_v1'}
PROFILES=('mode2','mode3','mode4')
GRIDS=(24,48,96,192)
TOL=.01

def select_grid(mode):
    require(type(mode) is int and mode in (2,3,4),'fixed modes only')
    ref=continuum_spectrum()[mode]['growth']; trials=[]
    for n in GRIDS:
        v=spectrum(n,D)[mode]['growth'];err=abs(v-ref)
        ok=err<=.005 and (v>0)==(ref>0)
        trials.append({'n':n,'growth':v,'error':err,'qualified':ok})
        if ok:break
    return {'mode':mode,'continuum_growth':ref,'selected_n':trials[-1]['n'] if trials[-1]['qualified'] else None,'trials':trials}

def interpolate(v,indices):
    x=np.arange(len(v)+1); full=np.r_[v,v[0]]
    return np.interp(x,indices,full[indices])[:-1]

def compress(v):
    v=np.asarray(v,dtype=float)
    require(v.shape==(48,) and np.isfinite(v).all(),'fixed finite sample grid required')
    full=np.r_[v,v[0]]; keep=[0,12,24,36,48]
    while True:
        residual=np.abs(v-interpolate(v,keep)); i=int(np.argmax(residual))
        if residual[i]<=TOL:break
        require(i not in keep,'interpolation stalled');keep=sorted(keep+[i])
    dense=interpolate(v,keep)
    uniform=[]
    for stride in (12,8,6,4,3,2,1):
        ix=list(range(0,49,stride)); e=float(np.max(np.abs(v-interpolate(v,ix))))
        uniform.append({'points':len(ix)-1,'error':e})
        if e<=TOL:break
    return {'indices':keep,'values':full[keep].tolist(),'reconstructed':dense.tolist(),'max_sample_error':float(np.max(np.abs(v-dense))), 'unique_points':len(keep)-1,'uniform_points':uniform[-1]['points'],'uniform_trials':uniform}

def run(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    rows=[]
    for profile in PROFILES:
        source=simulate(profile,48,.01); v=source['final'][0]
        rows.append({'profile':profile,'source_sha256':sha(source),'source':source,'compression':compress(v)})
    return {'schema':'adaptatio.report.v1','parameters':dict(p),'physical_validation':False,'spectral':[select_grid(m) for m in (2,3,4)],'fields':rows,'sample_tolerance':TOL,'spectral_tolerance':.005,'residues':[{'kind':'SAMPLE_ONLY','note':'Interpolation errors checked on stored samples, not between samples; no adaptive PDE solve or measured compute savings.'},{'kind':'GRID_SCOPE','note':'192-cell grid permitted for spectrum only; nonlinear fields on 48 cells.'}]}
