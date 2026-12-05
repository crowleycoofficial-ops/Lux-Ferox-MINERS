"""Bounded local civil/educational numerical benchmarks, no physical validation."""
import math
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.integrate import solve_ivp
from skimage.measure import marching_cubes


def require(ok, message):
    if not ok: raise ValueError(message)


def conduction(k, dx, dz, hot=1., cold=0.):
    """2D cell-centred FVM, unit depth, adiabatic sides, Dirichlet top/bottom.
    k indexed (z,x), dx/dz are cell widths in metres. Face harmonic resistance.
    """
    k=np.asarray(k,dtype=float); dx=np.asarray(dx,dtype=float); dz=np.asarray(dz,dtype=float)
    require(k.ndim==2 and dx.ndim==dz.ndim==1 and k.shape==(len(dz),len(dx)) and 1<=k.size<=16384,'mesh shape/limit')
    require(np.all(np.isfinite(k)) and np.all(k>0) and np.all(np.isfinite(dx)) and np.all(dx>0) and np.all(np.isfinite(dz)) and np.all(dz>0),'invalid properties')
    require(math.isfinite(hot) and math.isfinite(cold) and hot!=cold,'invalid boundary')
    nz,nx=k.shape; A=lil_matrix((k.size,k.size)); b=np.zeros(k.size)
    for z in range(nz):
        for x in range(nx):
            i=z*nx+x; ki=k[z,x]
            for zz,xx in ((z-1,x),(z+1,x),(z,x-1),(z,x+1)):
                if 0<=zz<nz and 0<=xx<nx:
                    g=dx[x]/(dz[z]/(2*ki)+dz[zz]/(2*k[zz,xx])) if zz!=z else dz[z]/(dx[x]/(2*ki)+dx[xx]/(2*k[zz,xx]))
                    A[i,i]+=g; A[i,zz*nx+xx]-=g
            if z==0:
                g=2*ki*dx[x]/dz[z]; A[i,i]+=g; b[i]+=g*hot
            if z==nz-1:
                g=2*ki*dx[x]/dz[z]; A[i,i]+=g; b[i]+=g*cold
    A=A.tocsr(); temp=spsolve(A,b).reshape(k.shape)
    qh=float(np.sum(2*k[0]*dx/dz[0]*(hot-temp[0]))); qc=float(np.sum(2*k[-1]*dx/dz[-1]*(temp[-1]-cold)))
    require(np.all(np.isfinite(temp)) and math.isfinite(qh) and math.isfinite(qc),'nonfinite solution')
    return {'mesh':[nz,nx],'conductance_W_m2K':qh/(sum(dx)*(hot-cold)), 'balance_W_per_m':abs(qh-qc),'linear_residual':float(np.max(np.abs(A@temp.ravel()-b))), 'temperature_min_K_relative':float(temp.min()),'temperature_max_K_relative':float(temp.max())}


def panel(width,thickness,fraction,topology,k1,k2,n):
    require(type(n) is int and 2<=n<=64 and 0<fraction<1 and width>0 and thickness>0,'panel parameters')
    if topology=='series':
        dx=[width/n]*n; dz=[thickness*fraction/n]*n+[thickness*(1-fraction)/n]*n
        k=np.repeat([k1,k2],n)[:,None]*np.ones((1,n))
    elif topology=='parallel':
        dx=[width*fraction/n]*n+[width*(1-fraction)/n]*n; dz=[thickness/n]*n
        k=np.ones((n,1))*np.repeat([k1,k2],n)[None,:]
    else: raise ValueError('unsupported topology')
    return conduction(k,dx,dz)


def truss():
    """Two-bar planar pin-jointed educational frame, small strain."""
    nodes=np.array([[-1.,0.],[1.,0.],[0.,1.]])
    E=1e9; area=1e-4; load=np.array([0.,-100.]); K=np.zeros((6,6))
    for a,b in [(0,2),(1,2)]:
        delta=nodes[b]-nodes[a]; L=np.linalg.norm(delta); direction=delta/L; v=np.r_[-direction,direction]; dofs=[2*a,2*a+1,2*b,2*b+1]
        K[np.ix_(dofs,dofs)]+=E*area/L*np.outer(v,v)
    u=np.zeros(6); u[4:]=np.linalg.solve(K[4:,4:],load)
    expected=-100*math.sqrt(2)/(E*area); reaction=(K@u)[:4].reshape(2,2).sum(axis=0)
    return {'displacement_m':u[4:].tolist(),'analytical_vertical_m':expected,'error_m':abs(float(u[5])-expected),'force_balance_N':float(np.linalg.norm(reaction+load)),'scope':'synthetic two-bar linear truss; no structural approval'}


def rc():
    """Low-voltage educational RC filter step response, not SPICE."""
    R=1000.; C=1e-6; V=1.; tau=R*C; t=np.linspace(0,5*tau,101)
    r=solve_ivp(lambda t,y:(V-y)/(R*C),(0,float(t[-1])),[0.],t_eval=t,rtol=1e-10,atol=1e-12)
    require(r.success,'ODE failure'); exact=V*(1-np.exp(-t/tau))
    return {'time_constant_s':tau,'samples':len(t),'maximum_error_V':float(np.max(np.abs(r.y[0]-exact))),'final_V':float(r.y[0,-1]),'scope':'ideal linear RC, scipy ODE; no SPICE'}


def robot():
    """Benign planar two-link positioning benchmark, no motion control."""
    L=np.array([.3,.2]); q=np.array([.4,.7]);
    def fk(a): return np.array([L[0]*np.cos(a[0])+L[1]*np.cos(sum(a)),L[0]*np.sin(a[0])+L[1]*np.sin(sum(a))])
    a,b=q; J=np.array([[-L[0]*np.sin(a)-L[1]*np.sin(a+b),-L[1]*np.sin(a+b)],[L[0]*np.cos(a)+L[1]*np.cos(a+b),L[1]*np.cos(a+b)]])
    d=1e-6; Jnum=np.column_stack([(fk(q+v*d)-fk(q-v*d))/(2*d) for v in np.eye(2)])
    return {'position_m':fk(q).tolist(),'jacobian_max_error_m_per_rad':float(np.max(np.abs(J-Jnum))),'scope':'kinematics only; no dynamics, collision, hardware or controller'}


def gyroid(n=32):
    """Sample a periodic implicit surface; output open-cell mesh, not a solid."""
    require(type(n) is int and 16<=n<=64,'gyroid resolution')
    x=np.linspace(0,2*np.pi,n); X,Y,Z=np.meshgrid(x,x,x,indexing='ij'); g=np.sin(X)*np.cos(Y)+np.sin(Y)*np.cos(Z)+np.sin(Z)*np.cos(X)
    vertices, faces, _, _=marching_cubes(g,level=0,spacing=(1/(n-1),)*3)
    return {'resolution':n,'vertices':vertices.tolist(),'faces':faces.tolist(),'scope':'unit-cell open isosurface, dimensionless; no wall thickness, no material property or manufacturing prediction'}
