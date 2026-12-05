"""Exact set inversion over the fixed catalog; bounds are not probabilities."""
from fractions import Fraction as F
from observabilitas.engine import STATES,TRUTH,UNIFORM,NAMES,observe,encode
from nidus_ferox.engine import require

def readings(s,names,error=F(0)):
    return tuple((n,observe(s,n),F(error)) for n in names)

def invert(obs):
    require(type(obs) in (tuple,list) and len(obs)<=len(NAMES),'invalid observations')
    for n,v,e in obs:
        require(n in NAMES and type(v) is F and type(e) is F and e>=0,'invalid reading')
    require(len({n for n,_,_ in obs})==len(obs),'duplicate observer ID')
    return tuple(s for s in STATES if all(abs(observe(s,n)-v)<=e for n,v,e in obs))

def run():
    cases=[]
    for label,s in [('gradient',TRUTH),('uniform',UNIFORM)]:
        for names in [(),('total',),('total','a0'),('a0','a1'),('total','a0','a1'),('total','a0','a1','b1')]:
            c=invert(readings(s,names));cases.append({'profile':label,'observers':list(names),'candidates':[encode(x) for x in c],'count':len(c)})
    return {'schema':'identificatio.report.v1','cases':cases,'residues':[{'kind':'UNIFORM_COUPLING_UNIDENTIFIABLE','scope':'all fixed observers insensitive to coupling when initial temperatures equal'}]}
