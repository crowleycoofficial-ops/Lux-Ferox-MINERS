"""Fixed, public scalar decay models, not a general equivalence prover."""
from fractions import Fraction as F
from formalis.engine import analyze
from nidus_ferox.engine import require,sha
DOMAINS={'thermal':(20,1500,'K'),'rc':(12,10,'V'),'abstract_decay':(1,60,'1')}
NEG=('quadratic','forced_thermal','invalid_units','unknown_denominator')
CANON=[{'monomial':[['y',1]],'coefficient':'-1'}]

def mapping(name):
    require(name in DOMAINS,'unknown fixed domain')
    r=analyze(name);require(r['status']=='NORMALIZED' and r['canonical']==CANON,'incompatible normalized equation')
    scale,ts,unit=DOMAINS[name]
    return {'domain':name,'signature':r['signature'],'canonical':r['canonical'],'scale':scale,'time_scale_s':ts,'unit':unit,'normalized_initial':'1','assumptions':r['assumptions']}

def run():
    maps=[mapping(n) for n in DOMAINS];neg=[]
    for n in NEG:
        a=analyze(n);match=a.get('canonical')==CANON and a['status']=='NORMALIZED'
        require(not match,'negative control matched')
        neg.append({'name':n,'formal_status':a['status'],'eligible':match,'formal_sha256':sha(a)})
    require(len({m['signature'] for m in maps})==1,'signature mismatch')
    return {'schema':'isomorphia.report.v1','mappings':maps,'negative_controls':neg,'residues':[{'kind':'NORMALIZED_EQUIVALENCE_ONLY','note':'Fixed scalar IVP under positive declared scales. Equal normalized mathematics does not imply physical identity or equal units.'}]}
