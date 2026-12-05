"""Set-valued diagnosis: distinguish certain from possible causes."""
from observabilitas_systemica.engine import STATES,PROFILES,measure,candidates
def faults(s):
    a,b,p,bias=s
    return {k for k,v in [('drive_a',not a),('drive_b',not b),('supply',not p),('meter_bias',bias!=0)] if v}
def diagnose(obs):
    states=candidates(obs)
    if not states:return {'status':'inconsistent','candidates':[],'certain':[],'possible':[]}
    sets=[faults(s) for s in states]
    return {'status':'identified' if len(states)==1 else 'ambiguous','candidates':[list(s) for s in states],'certain':sorted(set.intersection(*sets)),'possible':sorted(set.union(*sets))}
def run():
    rows=[]
    for profile in PROFILES:
        for s in STATES:
            obs={k:measure(s)[k] for k in profile}; rows.append({'truth':list(s),'observation':obs,**diagnose(obs)})
    return {'schema':'diagnostica179.v1','rows':rows,'physical_validation':False}
