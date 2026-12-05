"""Quantitative descriptors for fixed periodic sampled visual fields."""
import numpy as np
from nidus_ferox.engine import require,sha
P={'suite':'fixed_periodic_descriptors_v1'}
def describe(v):
    v=np.asarray(v,dtype=float);require(v.shape==(48,) and np.isfinite(v).all(),'fixed finite field required')
    centered=v-v.mean();f=np.abs(np.fft.rfft(centered))**2;f[1:-1]*=2;total=float(f.sum()); k=int(np.argmax(f[1:])+1) if total>1e-20 else None
    positive=v>0; transitions=int(np.count_nonzero(positive!=np.roll(positive,1)))
    return {'mean':float(v.mean()),'rms':float(np.sqrt(np.mean(v*v))),'peak_to_peak':float(np.ptp(v)),'dominant_mode':k,'dominant_power_fraction':float(f[k]/total) if k is not None else None,'positive_fraction':float(positive.mean()),'periodic_sign_transitions':transitions}
def run(a):
    require(a['schema']=='adaptatio.report.v1','wrong upstream schema');rows=[]
    for row in a['fields']:
        v=row['source']['final'][0];r=row['compression']['reconstructed'];d=describe(v);e=describe(r)
        shifted=describe(np.roll(v,7));rows.append({'profile':row['profile'],'source':d,'reconstructed':e,'shifted':shifted,'same_dominant_mode':d['dominant_mode']==e['dominant_mode'],'rms_error':abs(d['rms']-e['rms'])})
    return {'schema':'morphometria.report.v1','parameters':P,'upstream_sha256':sha(a),'physical_validation':False,'fields':rows,'residues':[{'kind':'DESCRIPTOR_LIMIT','note':'Dominant mode does not imply stability; signs near zero may change after interpolation.'}]}
