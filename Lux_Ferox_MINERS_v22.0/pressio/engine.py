"""Fixed offline replay of lot 117 panels under illustrative cost schedules."""
from fractions import Fraction as F
from polyphonia.engine import BUDGETS, STRATEGIES
SCHEDULES=('unit','edge_weighted')

def cost(c,schedule):
    if schedule=='unit':return 1
    if schedule=='edge_weighted':return 1+(c['features']['edges']+2)//3
    raise ValueError('unknown schedule')

def run(prior,source):
    cases={c['id']:c for c in source['cases']};rows=[]
    for p in prior['polyphonia']['panels']:
        if p['budget']!=16:continue
        for schedule in SCHEDULES:
            for b in BUDGETS:
                selected=[];spent=0;refuted=set()
                for sel in p['selected']:
                    c=cases[sel['id']];q=cost(c,schedule)
                    if spent+q>b:break
                    spent+=q;selected.append(sel['id']);refuted.update(c['refutes'])
                rows.append({'n':p['n'],'strategy':p['strategy'],'seed':p['seed'],'schedule':schedule,'budget':b,'spent':spent,'selected':selected,'refuted':sorted(refuted)})
    summary=[]
    for s in SCHEDULES:
        for b in BUDGETS:
            for p in STRATEGIES:
                rr=[r for r in rows if (r['schedule'],r['budget'],r['strategy'])==(s,b,p)]
                summary.append({'schedule':s,'budget':b,'strategy':p,'panels':len(rr),'all_three':sum(len(r['refuted'])==3 for r in rr),'mean_trials':str(F(sum(len(r['selected']) for r in rr),len(rr))),'mean_spent':str(F(sum(r['spent'] for r in rr),len(rr))),'mean_refutations':str(F(sum(len(r['refuted']) for r in rr),len(rr)))})
    return {'schema':'pressio.fixed.v1','rows':rows,'summary':summary,'scope':'static prefixes, stop at first unaffordable case; nominal cost only, not CPU or energy'}
