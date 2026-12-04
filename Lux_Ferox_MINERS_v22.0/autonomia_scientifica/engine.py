"""Lot 207: explicit request routing, no autonomous physical actions."""
from functools import lru_cache
from itertools import product
from copy import deepcopy
from designatio_experimenti.engine import HYPOTHESES,EXPERIMENTS
from circuitus_epistemicus.engine import session,verify
from fabricatio_integrata.engine import select as fabrication
from metabolismus_industrialis.engine import choose as metabolism
from scalabilitas_fabrilis.engine import CONCEPT
from laboratorium_automatum.engine import digest

@lru_cache(maxsize=3)
def _fabrication(profile): return fabrication(180,500,100,200,profile)
@lru_cache(maxsize=4)
def _metabolism(raw,qualified): return metabolism(raw,450,qualified,80)

def coordinate(truth,resources,available,profile,raw,qualified):
    if profile not in ('equipped','limited','no_test') or type(raw) is not int or raw<0 or type(qualified) is not bool: raise ValueError('invalid industrial profile')
    r=session(truth,resources,available); assert verify(r)
    fab=None; batch=None; gaps=r['history'][-1]['experiments']
    if r['status']!='identified_in_model':
        route='request_experimental_resources'; requests=[x for x in gaps if not x['feasible']]
    else:
        requests=[]; fab=deepcopy(_fabrication(profile))
        if fab['status']!='full_model_service': route='request_fabrication_capability'
        elif fab['selected']['concept']['id']!=CONCEPT['id']: route='batch_model_mismatch'
        else:
            batch=deepcopy(_metabolism(raw,qualified)); route='batch_plan_candidate' if batch['winner']['totals']['units']==9 else 'partial_batch_plan_candidate'
    # Independent production request; diagnosis does NOT qualify a new design.
    body=dict(schema='autonomia207.v1',science=r,industrial_request={'demand_m3h':180,'profile':profile,'raw_cap_g_per_period':raw,'recovery_qualification_assumed':qualified},resource_requests=requests,fabrication=fab,batch=batch,route=route,physical_execution=False,physical_validation=False,knowledge_promoted=False,qualification='not_performed')
    return {**body,'sha256':digest(body)}

def verify_report(r):
    try:
        s=r['science']; i=r['industrial_request']
        return r==coordinate(s['truth'],s['initial_resources'],s['available'],i['profile'],i['raw_cap_g_per_period'],i['recovery_qualification_assumed'])
    except (ValueError,TypeError,KeyError,AttributeError): return False

def run():
    return [coordinate(h,b,a,p,raw,q) for h,b,a,p,raw,q in product(HYPOTHESES,((2,2,3),(4,3,8)),(tuple(EXPERIMENTS),('idle','low','reference')),('equipped','limited','no_test'),(4500,6500),(False,True))]
