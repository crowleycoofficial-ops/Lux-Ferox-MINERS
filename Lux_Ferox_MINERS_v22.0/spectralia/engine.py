"""Exact spectral moments and separate floating eigenanalysis for a fixed catalogue."""
from fractions import Fraction as F
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from certitudo_numerica import engine as c

def run():
    rows=[]
    for name in c.CATALOG:
        n,e=c.geometry(name)
        for p in g.PROFILES:
            v=g.initial(n,p);l=g.lap(v,e);ll=g.lap(l,e)
            centered=sum(sum((v[i]-sum(v[j] for j in k)/len(k))**2 for i in k) for k in inv.components(n,e))
            mu1=sum(x*y for x,y in zip(v,l));mu2=sum(x*x for x in l);mu4=sum(x*x for x in ll)
            assert mu1==sum((v[i]-v[j])**2 for i,j in e) and mu2==sum(x*y for x,y in zip(v,ll))
            rows.append({'geometry':name,'profile':p,'centered_norm_squared':str(centered),'moment1':str(mu1),'moment2':str(mu2),'moment4':str(mu4),'rayleigh':str(mu1/centered) if centered else None})
    return {'schema':'spectralia.fixed.v1','cases':rows,'note':'Exact moments of a symmetric Laplacian: v^T L^k v; component-centered mass; not an eigenvalue certificate.'}

def diagnostics():
    import numpy as np
    rows=[]
    for name in c.CATALOG:
        n,e=c.geometry(name);L=np.zeros((n,n))
        for i,j in e:L[i,i]+=1;L[j,j]+=1;L[i,j]-=1;L[j,i]-=1
        z,U=np.linalg.eigh(L)
        for p in g.PROFILES:
            v=np.array(g.initial(n,p),dtype=float);w=U.T@v
            ref=np.array(g.reference(g.initial(n,p),e),dtype=float)
            reconstructed=U@((1-z/8)**8*w)
            rows.append({'geometry':name,'profile':p,'eigenvalues':z.tolist(),'modal_weights_K2':(w*w).tolist(),'high_mode_mass_K2':float(sum(w[z>4]**2)),'reconstruction_max_K':float(max(abs(ref-reconstructed))),'parseval_error_K2':float(abs(v@v-w@w))})
    return {'schema':'spectralia.diagnostics.v1','scope':'float64 diagnostics only, no certification, excluded from deterministic replay','cases':rows}
