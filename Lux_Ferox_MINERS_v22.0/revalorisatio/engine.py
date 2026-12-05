"""Reuse two archived limitations in fixed, offline mathematical tests."""
import math,struct
import numpy as np
from memoria_scientifica import engine as m
from episteme import engine as e
from nidus_ferox.engine import require,sha
from morphospatia.engine import spectrum
from morphostasis.engine import D

def closed_growth(q):
    tr=-2-1.05*q;det=1-.85*q+.05*q*q
    return (tr+math.sqrt(max(0,tr*tr-4*det)))/2

def run(index,claims):
    require(claims['index_sha256']==sha(index),'index mismatch')
    hits=m.query(index,'spatial_veritas','GRID_INDUCED_LINEAR_INSTABILITY');require(len(hits)==1,'missing counterexample')
    origin=hits[0]['source'];old=m.resolve(origin);require(old['mode']==4,'unexpected mode')
    trials=[]
    for n in (72,144):
        for k in (2,3,4):
            q=4*math.sin(math.pi*k/n)**2/(2*math.pi/n)**2
            actual=spectrum(n,D)[k]['growth'];ref=closed_growth(k*k);check=closed_growth(q)
            trials.append({'n':n,'mode':k,'growth':actual,'continuum':ref,'independent_formula_error':abs(actual-check),'sign_match':(actual>0)==(ref>0)})
    # Fixed codec: dense little-endian float64 vs index uint8 + float64; metadata excluded equally.
    data=m.load(e.A);sizes=[]
    for i,f in enumerate(data['fields']):
        v=f['source']['final'][0];c=f['compression'];ix=c['indices'][:-1];values=c['values'][:-1]
        dense=struct.pack('<48d',*v);sparse=b''.join(struct.pack('<Bd',j,x) for j,x in zip(ix,values))
        decoded=list(struct.iter_unpack('<Bd',sparse));require(decoded==list(zip(ix,values)),'codec roundtrip')
        points=[j for j,_ in decoded]+[48]; vals=[x for _,x in decoded]+[decoded[0][1]]
        restored=np.interp(np.arange(48),points,vals);error=float(np.max(np.abs(np.asarray(v)-restored)))
        require(error<=data['sample_tolerance'] and abs(error-c['max_sample_error'])<1e-14,'reconstruction mismatch')
        sizes.append({'profile':f['profile'],'dense_bytes':len(dense),'indexed_bytes':len(sparse),'difference_bytes':len(sparse)-len(dense),'sample_error':error,'source':e.evidence(e.A,f'/fields/{i}/compression')})
    return {'schema':'revalorisatio.report.v1','episteme_sha256':sha(claims),'counterexample_source':origin,'spectral_trials':trials,'codec_trials':sizes,'physical_validation':False,'residues':[{'kind':'CODEC_SCOPE','note':'Raw payload only, fixed grid, no headers; interpolation error rechecked after decoding; no solver speed claim.'},{'kind':'LINEAR_SCOPE','note':'New grids test linear spectral sign only, not nonlinear stability or physical validation.'}]}
