"""Bounded, dimensionless civil material morphology research. No physical property claims."""
import numpy as np
from scipy import ndimage
from skimage.measure import marching_cubes

FAMILIES=('gyroid','schwarz_p','schwarz_d','voronoi','reaction_diffusion')
def field(g,n):
    if type(n) is not int or not 16<=n<=64: raise ValueError('grid size 16..64')
    family=g['family']; freq=g['frequency']; seed=g['seed']; scale=g['hierarchy']
    if family not in FAMILIES or type(freq) is not int or not 1<=freq<=4 or type(seed) is not int or not 0<=seed<2**32 or not 0<=scale<=0.3: raise ValueError('invalid genome')
    rng=np.random.default_rng(seed); a=(np.arange(n)+.5)/n; x,y,z=np.meshgrid(a,a,a,indexing='ij'); t=2*np.pi*freq; X,Y,Z=x*t,y*t,z*t
    if family=='gyroid': v=np.sin(X)*np.cos(Y)+np.sin(Y)*np.cos(Z)+np.sin(Z)*np.cos(X)
    elif family=='schwarz_p': v=np.cos(X)+np.cos(Y)+np.cos(Z)
    elif family=='schwarz_d': v=np.cos(X)*np.cos(Y)*np.cos(Z)-np.sin(X)*np.sin(Y)*np.sin(Z)
    elif family=='voronoi':
        d1=np.full(x.shape,np.inf); d2=d1.copy()
        for p in rng.random((min(32,4*freq),3)):
            ds=0
            for c,b in zip((x,y,z),p):
                d=np.abs(c-b); ds=ds+np.minimum(d,1-d)**2
            d2=np.minimum(d2,np.maximum(d1,ds)); d1=np.minimum(d1,ds)
        v=np.sqrt(d2)-np.sqrt(d1)
    else:
        # Dimensionless Gray–Scott demonstrator, fixed coefficients; periodic grid.
        u=np.ones((n,n)); b=np.zeros_like(u); r=n//5; sl=slice(n//2-r,n//2+r)
        u[sl,sl]=.5; b[sl,sl]=.25; b+=rng.uniform(0,.01,b.shape)
        def lap(a): return sum(np.roll(a,s,axis=j) for j in (0,1) for s in (-1,1))-4*a
        for _ in range(160):
            uv=u*b*b; u,b=u+.16*lap(u)-uv+.035*(1-u),b+.08*lap(b)+uv-(.035+.062)*b
            if not np.isfinite(u).all() or not np.isfinite(b).all(): raise ValueError('unstable reaction diffusion')
        v=np.broadcast_to(b[:,:,None],x.shape)
    if not np.isfinite(v).all(): raise ValueError('nonfinite field')
    v=np.abs(v) if family in FAMILIES[:3] else v
    v=(v-v.min())/max(float(np.ptp(v)),1e-12)
    return v+scale*(np.cos(2*X)*np.cos(2*Y)*np.cos(2*Z))

def geometry(g,n):
    q=g['solid_fraction']
    if not .1<=q<=.8: raise ValueError('solid fraction .1.. .8')
    f=field(g,n); k=round(q*f.size); indices=np.argsort(f.ravel(),kind='stable')[:k]; mask=np.zeros(f.size,dtype=bool); mask[indices]=True
    return mask.reshape(f.shape)

def metrics(mask):
    if mask.ndim!=3 or not mask.any() or mask.all(): raise ValueError('two nonempty phases required')
    def conn(a):
        labels,count=ndimage.label(a); sizes=np.bincount(labels.ravel())[1:]; return int(count),float(sizes.max()/a.sum())
    solid_n,solid=conn(mask); void_n,void=conn(~mask)
    # Nonperiodic six-neighbour connectivity; interior interface voxel-face count.
    faces=sum(int(np.count_nonzero(np.diff(mask,axis=j))) for j in range(3)); n=mask.shape[0]
    return {'porosity':float(1-mask.mean()),'solid_components':solid_n,'void_components':void_n,'solid_largest_fraction':solid,'void_largest_fraction':void,'interface_faces':faces,'interface_area_proxy_per_unit_volume':faces/n**2}

def mesh(mask):
    # Pad with void to close the external boundary, normalized cube coordinates.
    n=mask.shape[0]; v,f,_,_=marching_cubes(np.pad(mask.astype(np.float32),1),.5,allow_degenerate=False); v=(v-.5)/n
    edges=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1); _,counts=np.unique(edges,axis=0,return_counts=True)
    return {'vertices':v.tolist(),'faces':f.tolist(),'edge_manifold_closed':bool(np.all(counts==2)),'coordinate_unit':'normalized_cube','scope':'voxel-derived surface; no fabrication certification'}

def obj(m):
    return '# dimensionless morphology candidate\n'+''.join('v %.9g %.9g %.9g\n'%tuple(v) for v in m['vertices'])+''.join('f %d %d %d\n'%tuple(i+1 for i in f) for f in m['faces'])
