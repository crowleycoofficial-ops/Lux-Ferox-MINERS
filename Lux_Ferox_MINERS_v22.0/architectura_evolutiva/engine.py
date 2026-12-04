"""Lot 171: compare fixed assemblies without a universal score."""
from fractions import Fraction as F
from decompositio_functionalis.engine import ARCHITECTURES,decomposition
from recompositio.engine import run as cases,EVENTS,PRICES

def run():
    rows=cases()['rows']; summaries=[]
    for a in ARCHITECTURES:
        for p in PRICES:
            r=[x for x in rows if x['architecture']==a and x['price_eur_kwh']==str(p) and x['qualification']=='model_qualified' and x['event']!='no_change']
            summaries.append({'architecture':a,'price_eur_kwh':str(p),'events':len(r),'retired_kg':str(sum(F(x['retired_kg']) for x in r)),'collateral_functions':sum(len(x['collateral_functions']) for x in r),'qualified_service_h':sum(x['qualified_service_h'] for x in r),'incremental_cost_eur':str(sum(F(x['incremental_year_cost_eur']) for x in r)), 'initial_cost_eur':decomposition(a)['initial_cost_eur']})
    # Compare one-year incremental cost, retired material and fulfilled service on like-for-like events.
    fronts=[]
    for e in EVENTS:
        for p in PRICES:
            group=[x for x in rows if x['event']==e and x['price_eur_kwh']==str(p) and x['qualification']=='model_qualified']
            def metrics(x):return (F(x['incremental_year_cost_eur']),F(x['retired_kg']),-x['qualified_service_h'])
            def dominates(a,b):return all(x<=y for x,y in zip(metrics(a),metrics(b))) and metrics(a)!=metrics(b)
            fronts.append({'event':e,'price_eur_kwh':str(p),'front':[x['architecture'] for x in group if not any(dominates(y,x) for y in group)]})
    return {'schema':'architectura171.v1','scope':'Six independent event cases, not a lifecycle or probabilistic expectation; Pareto conditional on sunk acquisition and model qualification.','summaries':summaries,'fronts':fronts,'physical_validation':False}
