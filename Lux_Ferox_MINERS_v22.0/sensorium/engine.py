"""Fixed synthetic observation combinations, exact intervals and provenance."""
from fractions import Fraction as F
from observabilitas.engine import TRUTH,GROUPS,encode
from identificatio.engine import readings,invert

def evaluate(obs,truth=TRUTH):
    c=invert(obs)
    return {'readings':[{'observer':n,'value':str(v),'error':str(e),'lineage':GROUPS[n]} for n,v,e in obs], 'count':len(c),'candidates':[encode(s) for s in c], 'truth_retained':truth in c,'distinct_lineages':len({GROUPS[n] for n,_,_ in obs}), 'status':'INCONSISTENT' if not c else 'UNIQUE_IN_CATALOG' if len(c)==1 else 'AMBIGUOUS'}

def run():
    names=('total','a0','a1')
    cases={str(e):evaluate(readings(TRUTH,names,e)) for e in (F(0),F(1,8),F(1,4),F(1,2),F(1))}
    return {'schema':'sensorium.report.v1','profile':encode(TRUTH),'uniform_absolute_bounds':cases,'residues':[{'kind':'BOUNDED_ERROR_NOT_CONFIDENCE_INTERVAL'}]}
