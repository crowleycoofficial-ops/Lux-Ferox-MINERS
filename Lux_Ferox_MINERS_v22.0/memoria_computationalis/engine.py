"""Bounded in-process cache for exact normalized recurrence intermediates."""
from fractions import Fraction as F
from nidus_ferox.engine import require,sha
from isomorphia.engine import CANON
VERSION='scalar_decay_fraction.v1'
METHODS=('euler','rk4'); STEPS=(8,16,32); HS=(F(1,16),F(1,32),F(1,64)); MODES=('none','endpoint','prefix')
SIGNATURE=sha(CANON)

def key(method,h,signature=SIGNATURE):
    require(method in METHODS and type(h) is F and h in HS and signature==SIGNATURE,'unsupported normalized recurrence')
    return (VERSION,signature,method,h,F(1))

def factor(method,h):
    key(method,h)
    return 1-h if method=='euler' else 1-h+h*h/2-h**3/6+h**4/24

class Memory:
    def __init__(self,mode):
        require(mode in MODES,'unknown cache mode');self.mode=mode;self.endpoints={};self.prefixes={};self.transitions=0;self.hits=0;self.requests=0;self.extended_requests=0
    def get(self,k,n):
        require(type(k) is tuple and len(k)==5 and k==key(k[2],k[3],k[1]),'invalid key')
        require(type(n) is int and n in STEPS,'invalid horizon');self.requests+=1
        if self.mode=='endpoint' and (k,n) in self.endpoints:
            self.hits+=1;return self.endpoints[k,n]
        if self.mode=='prefix':
            seq=self.prefixes.setdefault(k,[F(1)])
            if n<len(seq):self.hits+=1;return seq[n]
            self.extended_requests+=1;f=factor(k[2],k[3])
            while len(seq)<=n:seq.append(seq[-1]*f);self.transitions+=1
            return seq[n]
        f=factor(k[2],k[3]);v=F(1)
        for _ in range(n):v*=f;self.transitions+=1
        if self.mode=='endpoint':self.endpoints[k,n]=v
        return v
    def stats(self):
        return {'requests':self.requests,'hits_without_updates':self.hits,'prefix_extensions':self.extended_requests,'recurrence_updates':self.transitions,'stored_values':len(self.endpoints)+sum(map(len,self.prefixes.values())),'streams':len(self.prefixes)}

def run():
    rows=[]
    for mode in MODES:
        m=Memory(mode);k=key('euler',HS[0]);vals=[m.get(k,n) for n in (8,16,32,8,16,32)]
        require(vals[:3]==vals[3:],'reuse mismatch');rows.append({'mode':mode,**m.stats(),'values':list(map(str,vals))})
    return {'schema':'memoria_computationalis.report.v1','examples':rows,'residues':[{'kind':'CACHE_SCOPE','note':'Fixed bounded in-process exact recurrence cache. No persistent or cross-process cache. Cached values are immutable fractions.'}]}
