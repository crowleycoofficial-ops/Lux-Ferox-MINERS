"""Unknown change dates: fixed hazard model vs static and memoryless."""
from fractions import Fraction as F
from ego_scientificum.engine import REGIMES,PATHS,metrics
RULES=('STATIC','HAZARD_1_8','MEMORYLESS')
def run():
    rows={k:{rule:metrics(z,rule) for rule in RULES} for k,z in REGIMES.items()}
    groups={'stable':tuple(k for k in rows if k.startswith('stable')),'changing':tuple(k for k in rows if not k.startswith('stable'))}
    summary={g:{rule:{m:str(sum(F(rows[k][rule][m]) for k in keys)/len(keys)) for m in ('state_accuracy','predictive_brier','state_brier')} for rule in RULES} for g,keys in groups.items()}
    return {'schema':'plasticitas141.v1','rows':rows,'summary':summary,'regimes':{k:list(v) for k,v in REGIMES.items()},'path_evaluations':len(REGIMES)*len(RULES)*len(PATHS),'announced_boundary':False,'residues':['Synthetic directional evidence weighting is not a measure of human ego.','Switching cost changes decisions, not posterior probabilities; myopic policy is not a globally optimal policy.','Fixed symmetric hazard is a modeling assumption, not an inferred human or physical change rate.','Stable and changing regimes are hand specified; results do not establish institutional causation.']}
