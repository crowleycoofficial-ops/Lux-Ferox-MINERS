"""Lot 206: provenance-aware synthetic loop, replay, external observation abstention."""
from fractions import Fraction
from designatio_experimenti.engine import HYPOTHESES, EXPERIMENTS, predict
from laboratorium_automatum.engine import acquire, update, verify_chain, digest
from validatio_empirica.engine import assess
from inventio_scientifica.engine import gaps

def external_review(hs,experiment,observation,bound,independent=False):
    # External evidence is never promoted or mixed with simulated observations.
    hs=tuple(hs); gaps(hs,(0,0,0))
    if type(independent) is not bool: raise ValueError('invalid independence flag')
    if experiment not in EXPERIMENTS: raise ValueError('unknown experiment')
    y,b=Fraction(observation),Fraction(bound)
    if b<0: raise ValueError('negative bound')
    assessments={h:assess(predict(h,experiment),y,b,'external_unverified',independent) for h in hs}
    candidates=[h for h,a in assessments.items() if a['status']=='consistent'] if independent else None
    return dict(experiment=experiment,observation=str(y),bound=str(b),independence_declared=independent,assessments=assessments,conditional_candidates=candidates,status='external_review_required',physical_validation=False,knowledge_promoted=False)

def session(truth,resources,available=tuple(EXPERIMENTS)):
    if truth not in HYPOTHESES: raise ValueError('unknown synthetic truth')
    resources=tuple(resources); available=tuple(available)
    hs=HYPOTHESES; records=[]; history=[]; used=[]; left=list(resources)
    while True:
        d=gaps(hs,left,available,used); history.append(d); e=d['selected']
        if e is None: break
        record=acquire(e,truth,records[-1] if records else None); records.append(record); used.append(e)
        hs=update(hs,e,record['observation'])
        left=[x-record[k] for x,k in zip(left,('cost_eur','duration_min','energy_wh'))]
    body=dict(schema='circuitus206.v1',truth=truth,initial_resources=list(resources),available=list(available),remaining_resources=left,records=records,history=history,hypotheses=list(hs),status=d['status'],chain_valid=verify_chain(records),provenance='synthetic',physical_validation=False,knowledge_promoted=False)
    return {**body,'sha256':digest(body)}

def verify(report):
    try:
        return report==session(report['truth'],report['initial_resources'],report['available']) and verify_chain(report['records'])
    except (ValueError,TypeError,KeyError,AttributeError): return False
