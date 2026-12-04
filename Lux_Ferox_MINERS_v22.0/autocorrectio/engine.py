"""Versioned scientific claim correction on the fixed finite benchmark only."""
from fractions import Fraction as F
from hashlib import sha256
import json
from introspectio.engine import winners
def digest(obj):return sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
CLAIMS=(('C147-01','STATIC','MEMORYLESS','state_brier'),('C147-02','MIXTURE','WINDOW2','state_brier'),('C147-03','HAZARD','STATIC','predictive_brier'))
def corrections(rows):
    if not rows:raise ValueError('empty corpus')
    records=[]
    for ident,a,b,m in CLAIMS:
        failures=[{'scenario':k,'left':row[a][m],'right':row[b][m],'row_sha256':digest(row)} for k,row in sorted(rows.items()) if F(row[a][m])>F(row[b][m])]
        initial={'id':ident,'revision':0,'predicate':f'{a} {m} <= {b} {m} for every scenario','status':'HYPOTHESIS'}
        revised={'id':ident,'revision':1,'previous_sha256':digest(initial),'status':'REFUTED' if failures else 'NOT_REFUTED_ON_CORPUS','scope':sorted(rows),'counterexample_count':len(failures),'witnesses':failures,'corpus_sha256':digest(rows)}
        records.append({'initial':initial,'revision':revised,'revision_sha256':digest(revised)})
    mismatch=[{'scenario':k,'predictive':winners(row,'predictive_brier'),'latent':winners(row,'state_brier'),'row_sha256':digest(row)} for k,row in sorted(rows.items()) if not set(winners(row,'predictive_brier'))&set(winners(row,'state_brier'))]
    return {'schema':'autocorrectio147.v1','claims':records,'refuted':sum(r['revision']['status']=='REFUTED' for r in records),'metric_disagreement_witnesses':mismatch,'residues':['Observable forecast scores do not generally identify the best hidden-state estimator.','A ranking fitted to historical regimes need not transfer to unseen reliability or regime patterns.','Finite counterexamples refute universal claims; absence of counterexamples does not prove them.'],'historical_data_modified':False,'model_code_modified':False}
