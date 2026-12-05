from fractions import Fraction as F

def assess(predicted,observed,bound,provenance='synthetic',independent=True):
    p,o,b=map(F,(predicted,observed,bound))
    if b<0 or provenance not in ('synthetic','external_unverified'): raise ValueError('invalid evidence')
    residual=o-p
    return {'residual':str(residual),'status':('not_independent' if not independent else 'consistent' if abs(residual)<=b else 'inconsistent'),'provenance':provenance,'physical_validation':False}

def run():
    return {'schema':'validatio186.v1','rows':[{'predicted':80,'observed':80+d,'bound':b,'independent':i,**assess(80,80+d,b,independent=i)} for d in (-6,-3,0,3,6) for b in (0,3,6) for i in (False,True)]}
