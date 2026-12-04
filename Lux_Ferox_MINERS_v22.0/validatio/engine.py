from nidus_ferox.engine import require,sha
from palaeologia.engine import TEMPLATES
from discriminatio.engine import prediction

def run(paleo,questions,protocols):
    require(questions['source_sha256']==sha(paleo) and protocols['source_sha256']==sha(questions),'source mismatch')
    # Holdout truth defined separately from candidate scoring. Evaluate every possible pair, not just one.
    h=questions['hypotheses']; reports={}
    for name,p in protocols['protocols'].items():
        trials=[]
        for truth in h:
            observations=[prediction(truth,point) for point in p['points']]
            compatible=[x for x in h if [prediction(x,point) for point in p['points']]==observations]
            classes=sorted({x['class'] for x in compatible})
            trials.append({'synthetic_truth':truth,'observations':observations,'remaining':compatible,'class_status':classes[0] if len(classes)==1 else 'INCONCLUSIVE','truth_retained':truth in compatible})
        reports[name]={'trials':trials,'resolved':sum(t['class_status']!='INCONCLUSIVE' for t in trials),'truth_retained':sum(t['truth_retained'] for t in trials)}
    return {'schema':'validatio.report.v1','source_sha256':sha(protocols),'synthetic':True,'protocols':reports,'physical_validation':False,'historical_validation':False,'residues':[{'kind':'PATTERN_EQUALITY_NOT_TRANSMISSION','scope':'same geometry does not identify common cultural ancestry'},{'kind':'FINITE_SYNTHETIC_TEMPLATES_ONLY','scope':'no real image interpretation, no noise model'}]}
