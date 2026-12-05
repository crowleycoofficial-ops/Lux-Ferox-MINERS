"""Compare distinct refutations and discriminations per unique test, not output volume."""
from fractions import Fraction as F
from polyphonia import engine as p
from agon_scientificus import engine as a
from heterodoxia import engine as h
from divergentia_cognitiva.engine import SEEDS

def run(source=None,panels=None,agon=None):
    source=h.run() if source is None else source
    panels=p.run() if panels is None else panels
    agon=a.run(source) if agon is None else agon
    cases={r['id']:r for r in agon['cases']};metrics=[]
    for panel in panels['panels']:
        rows=[cases[s['id']] for s in panel['selected']];refuted=set();conflicts=set();first=None;contrib={}
        for j,(row,sel) in enumerate(zip(rows,panel['selected']),1):
            new=set(row['refuted'])-refuted;refuted.update(new);conflicts.update(row['conflicts'])
            contrib[sel['profile']]=contrib.get(sel['profile'],0)+len(new)
            if len(refuted)==3 and first is None:first=j
        metrics.append({**panel,'refuted':sorted(refuted),'conflicts':sorted(conflicts),'first_all_three':first,'commuting_controls':sum(r['actual'] for r in rows),'first_refutation_credit':contrib})
    summary=[]
    for n in (4,6):
        for b in p.BUDGETS:
            for s in p.STRATEGIES:
                r=[v for v in metrics if (v['n'],v['budget'],v['strategy'])==(n,b,s)];count=len(r)
                summary.append({'n':n,'budget':b,'strategy':s,'panels':count,'all_three':sum(v['first_all_three'] is not None for v in r),'mean_distinct_refutations':str(F(sum(len(v['refuted']) for v in r),count)), 'refutations_per_trial':str(F(sum(len(v['refuted']) for v in r),count*b)), 'mean_discriminated_pairs':str(F(sum(len(v['conflicts']) for v in r),count)), 'mean_duplicates_skipped':str(F(sum(v['duplicates_skipped'] for v in r),count)), 'mean_commuting_controls':str(F(sum(v['commuting_controls'] for v in r),count))})
    residues=[{'kind':'finite_hypothesis_ceiling','detail':'Only three false hypotheses are present; repeated seeds are not independent domains.'}, {'kind':'partial_predictions','detail':'Abstentions cannot discriminate competing hypotheses.'}, {'kind':'cost_limit','detail':'Equal unique trials do not imply equal CPU cost; duplicate skips are tracked separately.'}]
    return {'schema':'fecunditas.fixed.v1','summary':summary,'metrics':metrics,'residues':residues,'physical_validation':False}
