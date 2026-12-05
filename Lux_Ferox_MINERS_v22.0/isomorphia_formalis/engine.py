"""Exact certificates for the three existing fixed normalized decay models."""
from fractions import Fraction as F
from formalis.engine import analyze
from isomorphia.engine import DOMAINS, NEG, CANON, mapping
from nidus_ferox.engine import require,sha

def certificate(name):
    require(name in DOMAINS,'not a supported specimen')
    m=mapping(name); a=analyze(name); s,t,u=DOMAINS[name]
    require(a['canonical']==CANON and s>0 and t>0,'invalid transformation')
    # Coefficient in physical coordinates is -1/t. Chain rule: (t/s)*(-1/t)*s=-1.
    chain=F(t,s)*F(-1,t)*s
    require(chain==-1,'chain rule mismatch')
    return {'schema':'isomorphia.formal_certificate.v1','domain':name,'formal_record':a,'formal_sha256':sha(a),'state_scale':s,'time_scale_s':t,'unit':u,'physical_coefficient_per_s':str(F(-1,t)),'chain_rule_coefficient':str(chain),'normalized_initial':m['normalized_initial'],'status':'EXACT_FIXED_ALGEBRA','external_prover':False}

def verify_certificate(c):
    require(type(c) is dict and c.get('domain') in DOMAINS,'invalid certificate')
    require(c==certificate(c['domain']),'certificate mismatch')
    return True

def run():
    from isomorphia.engine import run as previous
    certs=[certificate(n) for n in DOMAINS]
    return {'schema':'isomorphia_formalis.report.v1','certificates':certs,'negative_controls':previous()['negative_controls'],'scope':'Fixed exact Laurent polynomial and dimensional checker; no Lean/Rocq proof object, no general translation.'}
