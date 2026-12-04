"""Compare equal-budget panels with exact, independent outcome evaluation."""
from fractions import Fraction as F
from heterodoxia import engine as h
from divergentia_cognitiva import engine as d

def run(source=None,panels=None):
    source=h.run() if source is None else source;panels=d.run() if panels is None else panels
    rows={r['id']:r for r in source['cases']};metrics=[]
    for p in panels['panels']:
        r=[rows[i] for i in p['ids']];refuted=set(x for v in r for x in v['refutes'])
        first=next((i for i,v in enumerate(r,1) if not v['commutes']),None)
        metrics.append({**p,'counterexamples':sum(not v['commutes'] for v in r),'refuted':sorted(refuted),'first_counterexample':first,'feature_strata':len({(v['features']['edges'],v['features']['connected'],v['features']['regular']) for v in r})})
    summary=[]
    for n in (4,6):
        for profile in d.PROFILES:
            r=[v for v in metrics if v['n']==n and v['profile']==profile];count=len(r)
            summary.append({'n':n,'profile':profile,'panels':count,'mean_counterexamples':str(F(sum(v['counterexamples'] for v in r),count)),'mean_refuted':str(F(sum(len(v['refuted']) for v in r),count)),'mean_strata':str(F(sum(v['feature_strata'] for v in r),count)),'all_three_refuted':sum(len(v['refuted'])==3 for v in r),'no_counterexample':sum(v['first_counterexample'] is None for v in r)})
    residues=[{'kind':'counterexample','hypothesis':hyp,'case':next(r['id'] for r in rows.values() if hyp in r['refutes'])} for hyp in h.HYPOTHESES if any(hyp in r['refutes'] for r in rows.values())]
    return {'schema':'ignis.fixed.v1','summary':summary,'metrics':metrics,'residues':residues,'scope':'24 tie/order seeds on each of two fixed corpora, not independent samples of scientific domains','physical_validation':False}
