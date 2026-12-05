"""Fixed scientific viewpoints, not autonomous agents. Compare four predetermined 4-case panels."""
from morphismus.engine import inspect
PANELS={
 'classicus':(('cycle','adjacent'),('cycle','alternating'),('complete','adjacent'),('matching','adjacent')),
 'mad_scientist':(('path','adjacent'),('path','alternating'),('path','ends'),('matching','alternating')),
 'transversalis':(('cycle','adjacent'),('path','adjacent'),('complete','adjacent'),('matching','adjacent')),
 'falsificator':(('path','adjacent'),('cycle','alternating'),('path','ends'),('complete','ends'))}
def run():
    rows=[]
    for name,panel in PANELS.items():
        cases=[inspect(*c) for c in panel];rows.append({'profile':name,'checks':len(cases),'exact':sum(c['commutes'] for c in cases),'counterexamples':sum(not c['commutes'] for c in cases),'cases':cases})
    return {'schema':'oxygena.fixed_profiles.v1','profiles':rows,'scope':'manual fixed panels, no LLM, autonomous search, network or execution of external code','selection_bias':'Panels deliberately chosen, not a randomized evaluation of profile performance.','physical_validation':False}
