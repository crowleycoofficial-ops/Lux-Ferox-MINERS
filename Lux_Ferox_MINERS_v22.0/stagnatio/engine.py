"""Finite historical saturation accounting, not an open-ended search."""
from fractions import Fraction as F

def run(prior):
    groups=[g for g in prior['anti_slop_scientificum']['groups'] if g['schedule']=='unit']
    rows=[]; previous=set(); old_trials=0; old_cases=0
    for g in sorted(groups,key=lambda g:g['budget']):
        evidence={(x['case'],x['hypothesis']) for x in g['evidence']}
        if not previous<=evidence: raise ValueError('non-nested evidence')
        trials=g['trial_occurrences']; cases=g['distinct_cases']; delta=len(evidence-previous)
        rows.append({'budget':g['budget'],'trial_occurrences':trials,'distinct_cases':cases,'distinct_evidence':len(evidence),'delta_trials':trials-old_trials,'delta_cases':cases-old_cases,'delta_evidence':delta,'marginal_evidence_per_trial':str(F(delta,trials-old_trials))})
        previous=evidence;old_trials=trials;old_cases=cases
    return {'schema':'stagnatio.fixed.v1','rows':rows,'scope':'nested historical panels; differences are accounting increments, not independent samples or universal saturation'}
