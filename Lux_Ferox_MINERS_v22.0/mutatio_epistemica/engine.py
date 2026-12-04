"""Fixed staged audit of four mathematical statements with explicit abstentions."""
from agon_scientificus.engine import predictions
from heterodoxia.engine import HYPOTHESES

def run(source,novel):
    old=source['cases'];stages=[('regular_only',[c for c in old if c['features']['regular']]),('other_historical',[c for c in old if not c['features']['regular']]),('new_perturbations',novel['new_cases'])]
    tally={h:{'agree':0,'refute':0,'abstain':0,'first_counterexample':None} for h in HYPOTHESES};history=[];events=[];seen=set()
    def status(t):return 'REFUTED' if t['refute'] else ('COMPATIBLE_ON_TESTS' if t['agree'] else 'UNTESTED')
    for label,cases in stages:
        for c in cases:
            if c['id'] in seen:raise ValueError('duplicate id')
            seen.add(c['id'])
            for h,p in predictions(c).items():
                t=tally[h];before=status(t)
                if p is None:t['abstain']+=1
                elif p==c['commutes']:t['agree']+=1
                else:
                    t['refute']+=1
                    if t['first_counterexample'] is None:t['first_counterexample']={'id':c['id'],'prediction':p,'actual':c['commutes'],'defect':c['defect'],'edges':c['edges'],'n':c['n']}
                after=status(t)
                if after!=before:events.append({'stage':label,'case':c['id'],'hypothesis':h,'before':before,'after':after})
        history.append({'stage':label,'new_cases':len(cases),'cumulative_cases':len(seen),'hypotheses':{h:{**t,'status':status(t)} for h,t in tally.items()}})
    return {'schema':'mutatio.fixed.v1','history':history,'transitions':events,'scope':'deliberately biased regular-first order; compatibility is not proof; refutation is not erased by later agreements','residues':[{'kind':'finite_saturation','detail':'A plateau in a finite corpus is not universal scientific stagnation.'},{'kind':'signature_collision','detail':'Identical coarse predictions do not identify a graph.'},{'kind':'selection_bias','detail':'Regular-first stage suppresses tests of regularity necessity; abstention is not support.'}]}
