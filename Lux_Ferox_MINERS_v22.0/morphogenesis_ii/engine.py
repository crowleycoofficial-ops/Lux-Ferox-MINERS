"""Fixed visual motif conversion, not a physical or manufacturing model."""
import numpy as np
from nidus_ferox.engine import require,sha
from morphogenesis.geometry import field
from morphometria.engine import describe
P={'suite':'fixed_visual_motif_bridge_v1'}

def visual(v):
    v=np.asarray(v,dtype=float);require(v.shape==(48,) and np.isfinite(v).all(),'fixed finite samples required')
    # Fixed common vertical scale; no amplification of weak modes.
    return [[round(i/48,9),round(float(x),9)] for i,x in enumerate(np.r_[v,v[0]])]

def svg(points):
    path=' '.join(('M' if i==0 else 'L')+f'{20+560*x:.5f} {100-100*y:.5f}' for i,(x,y) in enumerate(points))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 200"><rect width="600" height="200" fill="#fff"/><path d="M20 100 H580" stroke="#aaa"/><path d="'+path+'" fill="none" stroke="#225b75" stroke-width="2"/></svg>\n'

def run(a,m):
    require(m['upstream_sha256']==sha(a),'upstream mismatch')
    rows=[]
    for row,desc in zip(a['fields'],m['fields']):
        # Mode 4 is documented, not certified as a continuum instability.
        points=visual(row['source']['final'][0]);text=svg(points)
        rows.append({'profile':row['profile'],'source_sha256':row['source_sha256'],'points':points,'svg':text,'descriptor':desc['source'],'continuum_linear_instability':row['profile'] in ('mode2','mode3')})
    # Historical generator reference: fixed dimensionless field; no equivalence claim.
    genome={'family':'reaction_diffusion','frequency':1,'seed':45,'hierarchy':0.0}
    old=field(genome,48)[:,24,24]
    return {'schema':'morphogenesis_ii.report.v1','parameters':P,'upstream_sha256':sha(m),'physical_validation':False,'visuals':rows,'historical_reference':{'genome':genome,'slice':[24,24],'descriptor':describe(old),'points':visual(old),'relation':'comparison_only'},'residues':[{'kind':'NO_PHYSICAL_GEOMETRY','note':'2D visual polylines only; no physical material, 3D fabrication, or proof of equivalence to historical Gray-Scott field.'},{'kind':'GRID_INDUCED_MODE4','note':'Mode 4 visualization preserved as finite-time numerical result, not certified continuum instability.'}]}
