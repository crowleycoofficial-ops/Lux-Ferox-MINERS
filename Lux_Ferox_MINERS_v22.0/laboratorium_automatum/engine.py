"""Synthetic acquisition only. Hashes prove local consistency, not authenticity."""
import hashlib,json
from fractions import Fraction as F
from designatio_experimenti.engine import HYPOTHESES,EXPERIMENTS,predict

def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def acquire(e,truth,previous=None):
    if previous is not None and not verify(previous): raise ValueError('invalid predecessor')
    if previous is not None and previous['synthetic_truth']!=truth: raise ValueError('inconsistent synthetic specimen')
    value=str(predict(truth,e)); _,cost,duration,energy=EXPERIMENTS[e]
    body={'schema':'laboratorium188.v1','experiment':e,'synthetic_truth':truth,'observation':value,'unit':'m3/h','provenance':'synthetic','physical_validation':False,'sequence':1 if previous is None else previous['sequence']+1,'parent':None if previous is None else previous['sha256'],'cost_eur':cost,'duration_min':duration,'energy_wh':energy}
    return {**body,'sha256':digest(body)}
def verify(record):
    try:
        body={k:v for k,v in record.items() if k!='sha256'}
        expected=acquire(body['experiment'],body['synthetic_truth']); fields=set(expected)
        return set(record)==fields and digest(body)==record['sha256'] and all(record[k]==expected[k] for k in fields-{'sequence','parent','sha256'}) and type(record['sequence']) is int and record['sequence']>=1 and ((record['sequence']==1 and record['parent'] is None) or (record['sequence']>1 and isinstance(record['parent'],str) and len(record['parent'])==64))
    except (ValueError,KeyError,TypeError): return False
def verify_chain(records):
    return all(verify(r) and r['sequence']==i+1 and r['parent']==(records[i-1]['sha256'] if i else None) and (not i or r['synthetic_truth']==records[0]['synthetic_truth']) for i,r in enumerate(records))
def update(hypotheses,e,observation,bound=0):
    b=F(bound); y=F(observation)
    if b<0: raise ValueError('negative bound')
    return tuple(h for h in hypotheses if abs(predict(h,e)-y)<=b)
def run(): return [acquire(e,h) for h in HYPOTHESES for e in EXPERIMENTS]
