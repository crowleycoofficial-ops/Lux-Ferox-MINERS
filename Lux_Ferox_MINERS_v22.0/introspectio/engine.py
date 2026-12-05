"""Audit of finite offline probability forecasts."""
from fractions import Fraction as F
from memoria_adaptiva.engine import RULES
METRICS=('predictive_brier','state_brier')
def winners(row, metric):
    if metric not in METRICS or set(row)!=set(RULES):raise ValueError('invalid metric or rules')
    scores={r:F(row[r][metric]) for r in RULES}
    if any(not 0<=s<=1 for s in scores.values()):raise ValueError('invalid score')
    return [r for r in RULES if scores[r]==min(scores.values())]
def audit(rows):
    cases={}
    for name,row in sorted(rows.items()):
        p=winners(row,'predictive_brier');s=winners(row,'state_brier')
        cases[name]={'predictive_winners':p,'state_winners':s,'disjoint':not bool(set(p)&set(s)), 'predictive_selected_state_regret':str(F(row[p[0]]['state_brier'])-F(row[s[0]]['state_brier']))}
    return {'schema':'introspectio145.v1','cases':cases,'disjoint_winners':sum(c['disjoint'] for c in cases.values()),'case_count':len(cases),'tie_rule':'first in inherited RULES order','state_truth_available_only_in_simulation':True}
