"""Replay of fixed observation revisions in the two-cell toy model."""
from fractions import Fraction as F
from observabilitas.engine import NAMES,TRUTH,observe
from sensorium.engine import evaluate
from nidus_ferox.engine import require,sha
from parcimonia.engine import cost
# Explicit scripted events, not an autonomous collector.
EVENTS=(('add','total',F(10),F(0)),('add','total_copy',F(10),F(0)),('add','a0',F(6),F(0)),('add','a1',F(11,2),F(0)),('revise','a1',F(23,4),F(0)),('add','b1',F(9,2),F(0)),('revise','a1',F(11,2),F(0)),('remove','b1',None,None),('revise','a1',F(11,2),F(1,4)),('remove','a1',None,None),('add','b1',F(9,2),F(0)))

def replay(events=EVENTS):
    require(type(events) in (tuple,list) and len(events)<=32,'invalid event sequence')
    active={};history=[];previous=None
    for i,(op,n,v,e) in enumerate(events):
        require(n in NAMES and op in ('add','revise','remove'),'invalid event')
        if op=='remove':
            require(n in active and v is None and e is None,'invalid remove');del active[n]
        else:
            require((n not in active if op=='add' else n in active) and type(v) is F and type(e) is F and e>=0,'invalid update');active[n]=(n,v,e)
        state=evaluate(tuple(active[k] for k in NAMES if k in active),TRUTH)
        event={'operation':op,'observer':n,'value':str(v) if v is not None else None,'error':str(e) if e is not None else None}
        record={'step':i+1,'event':event,'previous':previous,'active_nominal_cost':cost(active),'evaluation':state}
        previous=sha(record);history.append({**record,'id':previous})
    return history

def run():
    return {'schema':'quorum_dynamica.report.v1','history':replay(),'residues':[{'kind':'REVISION_CAN_REOPEN_AMBIGUITY'},{'kind':'COHERENT_UNIQUE_CAN_BE_WRONG'},{'kind':'REMOVAL_NOT_PROOF_OF_SENSOR_FAULT'}]}
