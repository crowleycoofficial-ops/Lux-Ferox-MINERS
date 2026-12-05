"""Minimax experiment selection; no physical control or probability claims."""
from designatio_experimenti.engine import HYPOTHESES,EXPERIMENTS,metrics
from laboratorium_automatum.engine import acquire,update,verify_chain

def select(hs,budget,minutes,energy,used=()):
    hs=tuple(hs)
    if any(type(x) is not int or x<0 for x in (budget,minutes,energy)): raise ValueError('invalid resource bounds')
    if len(set(hs))!=len(hs) or any(h not in HYPOTHESES for h in hs): raise ValueError('invalid hypotheses')
    if not hs: return {'status':'model_inconsistent','experiment':None}
    if len(hs)==1: return {'status':'identified_in_model','experiment':None}
    feasible=[]
    for e,(_,c,t,w) in EXPERIMENTS.items():
        if e in used or c>budget or t>minutes or w>energy: continue
        m=metrics(e,hs)
        if m['worst_remaining']<len(hs): feasible.append((m['worst_remaining'],-m['separated_pairs'],c,t,w,e))
    if not feasible: return {'status':'no_informative_feasible_experiment','experiment':None}
    return {'status':'selected','experiment':min(feasible)[-1]}
def session(truth,budget,minutes,energy):
    if truth not in HYPOTHESES: raise ValueError('unknown synthetic truth')
    hs=HYPOTHESES; records=[]; used=[]; initial=(budget,minutes,energy)
    while True:
        decision=select(hs,budget,minutes,energy,used); e=decision['experiment']
        if e is None: break
        record=acquire(e,truth,records[-1] if records else None); records.append(record); used.append(e)
        hs=update(hs,e,record['observation']); budget-=record['cost_eur']; minutes-=record['duration_min']; energy-=record['energy_wh']
    return {'truth':truth,'initial_resources':initial,'remaining_resources':[budget,minutes,energy],'hypotheses':hs,'status':decision['status'],'records':records,'chain_valid':verify_chain(records),'physical_validation':False}
def run(): return [session(h,b,t,w) for h in HYPOTHESES for b in (0,2,4,8) for t in (2,6) for w in (3,15)]
