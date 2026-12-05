"""Held-out topology evaluation of a fixed polynomial surrogate."""
from fractions import Fraction as F
from geminus_digitalis import engine as g
TOL=F(1,4)

def case(name,profile,c):
    n,links=g.geometry(name);v=g.initial(n,profile);ref=g.reference(v,links); pred=g.predict(v,links,c)
    baseline=(sum(v)/n,)*n
    err=max(abs(a-b) for a,b in zip(ref,pred));be=max(abs(a-b) for a,b in zip(ref,baseline))
    return {'geometry':name,'profile':profile,'nodes':n,'edges':len(links),'partition':'train' if name in g.TRAIN else 'heldout','reference_K':[str(x) for x in ref],'prediction_K':[str(x) for x in pred],'max_error_K':float(err),'mean_baseline_max_error_K':float(be),'qualified':err<=TOL,'energy_residual_J':str(sum(pred)-sum(v)),'range_preserved':min(pred)>=min(v) and max(pred)<=max(v)}

def run():
    c=g.fit(); rows=[case(n,p,c) for n in g.TRAIN+g.HOLDOUT for p in g.PROFILES]
    return {'schema':'generalisatio.fixed.v1','tolerance_K':float(TOL),'cases':rows,'summary':{part:{'cases':len(a),'qualified':sum(x['qualified'] for x in a),'max_error_K':max(x['max_error_K'] for x in a),'max_baseline_error_K':max(x['mean_baseline_max_error_K'] for x in a),'range_violations':sum(not x['range_preserved'] for x in a)} for part in ('train','heldout') for a in [[x for x in rows if x['partition']==part]]}}
