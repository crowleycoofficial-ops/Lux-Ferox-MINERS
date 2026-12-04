"""Count distinct verified evidence separately from repeated occurrences."""
from heterodoxia.engine import HYPOTHESES

def run(pressure,source):
    cases={c['id']:c for c in source['cases']};groups=[]
    for schedule in ('unit','edge_weighted'):
        for budget in (4,8,12,16):
            rows=[r for r in pressure['rows'] if (r['schedule'],r['budget'])==(schedule,budget)]
            ids=[i for r in rows for i in r['selected']];claims=[(i,h) for i in ids for h in cases[i]['refutes']]
            distinct=sorted(set(claims));groups.append({'schedule':schedule,'budget':budget,'panels':len(rows),'trial_occurrences':len(ids),'distinct_cases':len(set(ids)),'repeated_cases':len(ids)-len(set(ids)),'refutation_occurrences':len(claims),'distinct_evidence_pairs':len(distinct),'repeated_evidence_pairs':len(claims)-len(distinct),'distinct_refuted_hypotheses':len({h for _,h in distinct}),'evidence':[{'case':i,'hypothesis':h} for i,h in distinct]})
    return {'schema':'anti_slop.fixed.v1','groups':groups,'scope':'duplicate evidence is not independent evidence; repeated tests may still support reproducibility; no textual quality classifier'}
