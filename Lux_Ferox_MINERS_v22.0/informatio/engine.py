"""Offline information-theory benchmark for synthetic civil thermal observations."""
import math, struct, zlib, random
from collections import Counter
from cybernetica.engine import run as thermal_run, validate as thermal_validate
from materia_prima.engine import MateriaWorld
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys
from synapse.engine import freeze
MODEL='informatio.thermal.v1'
POLICIES=('raw','lossless','quantized','erasure')
SPEC={'model':MODEL,'scope':'offline synthetic civil greenhouse observations; no physical sensor or network','units':{'temperature':'degC','entropy':'bit/symbol','payload':'byte','error':'K'},'physical_validation':False}

def entropy(xs):
    n=len(xs)
    return math.fsum(-c/n*math.log2(c/n) for c in sorted(Counter(xs).values())) if n else None

def mutual(xs,ys):
    require(len(xs)==len(ys) and len(xs)>0,'paired nonempty samples required')
    return max(0.,entropy(xs)+entropy(ys)-entropy(list(zip(xs,ys))))

def validate(p):
    keys(p,'policy thermal quantum_mK erasure_permille seed')
    require(p['policy'] in POLICIES,'unknown policy'); thermal_validate(p['thermal'])
    for k,lo,hi in [('quantum_mK',1,2000),('erasure_permille',0,1000),('seed',0,2**32-1)]:
        require(type(p[k]) is int and lo<=p[k]<=hi,k+' out of bounds')
    return freeze(p)

def pack(xs): return struct.pack('<'+'i'*len(xs),*xs)
def unpack(data,n):
    require(len(data)==4*n,'payload length mismatch'); return list(struct.unpack('<'+'i'*n,data))

def run(parameters):
    p=validate(parameters)
    return run_from_thermal(p,thermal_run(p['thermal']))

def run_from_thermal(parameters,upstream):
    # The caller supplies a trusted, checked thermal report (e.g. COMPUTATIO cache).
    # This is not a proof of the physical validity or authenticity of the source.
    p=validate(parameters)
    require(upstream.get('schema')=='cybernetica.report.v1' and upstream.get('parameters')==p['thermal'] and upstream.get('check_passed') is True,'upstream report mismatch')
    require(len(upstream['history'])==p['thermal']['steps'],'upstream history length mismatch')
    truth=[r['temperature_C'] for r in upstream['history']]; n=len(truth)
    ref=[round(t*1000) for t in truth]; raw=pack(ref); baseline=len(raw)
    q=p['quantum_mK']; mode=p['policy']; mask=[True]*n
    if mode=='quantized': encoded=[round(v/q)*q for v in ref]
    else: encoded=ref.copy()
    if mode=='erasure':
        rng=random.Random(p['seed']); mask=[rng.randrange(1000)>=p['erasure_permille'] for _ in ref]
        # One byte per sample marks receipt; no missing observations fabricated.
        values=[v for v,ok in zip(encoded,mask) if ok]; payload=bytes(mask)+pack(values)
        require(list(payload[:n])==[int(x) for x in mask],'mask roundtrip')
        it=iter(unpack(payload[n:],sum(mask))); decoded=[next(it) if ok else None for ok in mask]
    elif mode in ('lossless','quantized'):
        payload=zlib.compress(pack(encoded),level=6); decoded=unpack(zlib.decompress(payload),n)
    else: payload=raw; decoded=unpack(payload,n)
    require(decoded==[v if ok else None for v,ok in zip(encoded,mask)],'codec mismatch')
    kept=[i for i in range(n) if mask[i]]; errors=[abs(decoded[i]/1000-truth[i]) for i in kept]
    # Empirical information on common discrete alphabet: 1 K bins. Not channel capacity.
    x=[ref[i]//1000 for i in kept]; y=[decoded[i]//1000 for i in kept]
    full_x=[v//1000 for v in ref]; full_y=[v//1000 if v is not None else 'ERASED' for v in decoded]
    raw_e=entropy(ref); kept_e=entropy([decoded[i] for i in kept]); mi=mutual(full_x,full_y)
    metrics={'samples':n,'received':len(kept),'coverage':len(kept)/n,'raw_bytes':baseline,'payload_bytes':len(payload),'payload_ratio':len(payload)/baseline,'entropy_reference_bits':raw_e,'entropy_received_bits':kept_e,'reference_bin_entropy_bits':entropy(full_x),'mutual_information_all_bins_bits':mi,'mutual_information_received_bins_bits':mutual(x,y) if kept else None,'duplicate_sensor_joint_entropy_bits':entropy(list(zip(ref,ref))),'duplicate_sensor_mutual_information_bits':mutual(ref,ref),'mae_K':math.fsum(errors)/len(errors) if errors else None,'max_error_K':max(errors) if errors else None,'exact_received_mK':all(decoded[i]==ref[i] for i in kept) if kept else None,'logical_samples_processed':n}
    residues=[]
    if len(kept)<n: residues.append({'kind':'missing_observations','indices':[i for i in range(n) if not mask[i]]})
    if mode=='quantized': residues.append({'kind':'quantization','quantum_mK':q,'max_error_K':metrics['max_error_K']})
    return freeze({'schema':'informatio.report.v1','spec':SPEC,'parameters':p,'upstream_sha256':sha(upstream),'reference_C':truth,'reference_mK':ref,'received_mK':decoded,'time_s':[r['time_s'] for r in upstream['history']],'payload_hex':payload.hex(),'metrics':metrics,'residues':residues,'check_passed':True,'physical_validations':0})

def compare(parameters):
    p=validate(parameters); return {'schema':'informatio.comparison.v1','reports':{m:run({**p,'policy':m}) for m in POLICIES}}

class InformatioWorld(MateriaWorld):
    def run_information(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='informatio:'+sha({'model':MODEL,'parameters':p}); cost=p['thermal']['steps']
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'informatio replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_information(self):
        result=self.verify_materia(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('informatio:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='informatio:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'informatio replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'informatio residue missing')
                    ids.add(rid)
        return {**result,'information_reports':len(ids),'information_replay':'PASS'}
