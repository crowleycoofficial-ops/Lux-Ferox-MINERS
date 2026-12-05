"""Fixed offline comparisons with calibration/test split."""
from fractions import Fraction as F
from memoria_adaptiva.engine import RULES,metrics
from introspectio.engine import METRICS,winners
from functools import lru_cache
import json
HOLDOUT={}
for label,z,r in [('weak_stable',(0,)*8,F(3,5)),('strong_reversal',(0,0,1,1,1,1,0,0),F(17,20)),('weak_reversal',(0,0,1,1,0,0,0,0),F(3,5)),('late_change',(0,0,0,0,0,0,0,1),F(3,4))]:
    HOLDOUT[label+'_0']=(z,r);HOLDOUT[label+'_1']=(tuple(1-b for b in z),r)
@lru_cache(maxsize=1)
def _heldout_json():return json.dumps({k:{r:metrics(z,p,r) for r in RULES} for k,(z,p) in HOLDOUT.items()},sort_keys=True)
def heldout():return json.loads(_heldout_json())
def means(rows):
    if not rows:raise ValueError('empty corpus')
    return {r:{m:str(sum(F(row[r][m]) for row in rows.values())/len(rows)) for m in METRICS} for r in RULES}
def compare(train,test):
    if set(train)&set(test):raise ValueError('overlapping scenario identifiers')
    a,b=means(train),means(test)
    selected={m:winners(a,m)[0] for m in METRICS}
    oracle={m:str(sum(min(F(row[r][m]) for r in RULES) for row in test.values())/len(test)) for m in METRICS}
    return {'schema':'metaheuristica146.v1','train_count':len(train),'test_count':len(test),'train_means':a,'test_means':b,'selected_on_train':selected,'test_best_fixed':{m:winners(b,m) for m in METRICS},'test_per_case_oracle_lower_bound':oracle,'oracle_is_not_deployable':True,'holdout_scenarios':{k:{'state':list(z),'reliability':str(p)} for k,(z,p) in HOLDOUT.items()},'path_evaluations':len(test)*len(RULES)*256,'test_rows':test}
