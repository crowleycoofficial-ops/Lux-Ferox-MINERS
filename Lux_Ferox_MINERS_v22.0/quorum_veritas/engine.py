"""Fixed synthetic common-error and leave-lineage-out checks."""
from fractions import Fraction as F
from observabilitas.engine import TRUTH,GROUPS
from identificatio.engine import readings
from sensorium.engine import evaluate

def run():
    # Known synthetic shared offset, not an estimator of real sensor failures.
    honest=readings(TRUTH,('total','a0','a0_copy','a1','b0','b1'))
    biased=tuple((n,v+(1 if GROUPS[n]=='thermometer_a' else 0),e) for n,v,e in honest)
    only_initial=tuple(r for r in biased if r[0] in ('total','a0','a0_copy'))
    before=evaluate(only_initial)
    all_bad=evaluate(biased)
    leave={g:evaluate(tuple(r for r in biased if GROUPS[r[0]]!=g)) for g in sorted({GROUPS[n] for n,_,_ in biased})}
    # Consistent shared error can yield a unique wrong state: x,y both offset by 1,
    # total readout is also shifted. This is a separate, deliberately biased fixture.
    coherent=readings((7,5,TRUTH[2]),('total','a0','a0_copy','a1','b0','b1'))
    return {'schema':'quorum_veritas.report.v1','honest':evaluate(honest),'biased_initial':before,'biased_full':all_bad,'leave_lineage_out':leave,'coherent_bias':evaluate(coherent),'missing_temporal':evaluate(readings(TRUTH,('total','a0','b0'))),'residues':[{'kind':'SHARED_BIAS_CAN_EXCLUDE_TRUTH'},{'kind':'CONSISTENT_WRONG_RECONSTRUCTION'},{'kind':'LEAVE_GROUP_OUT_NOT_CAUSAL_PROOF'}]}
