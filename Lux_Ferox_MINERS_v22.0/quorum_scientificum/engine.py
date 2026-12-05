"""Sufficiency of fixed observation subsets; no voting or agent orchestration."""
from itertools import combinations
from observabilitas.engine import TRUTH,UNIFORM,NAMES,GROUPS
from identificatio.engine import readings,invert
from sensorium.engine import evaluate

POOL=('total','total_copy','a0','a0_copy','a1','b0','gap','b1')
def run():
    suites={}
    for label,s in [('gradient',TRUTH),('uniform',UNIFORM)]:
        rows=[];minimal=[];hist=[]
        for k in range(len(POOL)+1):
            unique=0
            for names in combinations(POOL,k):
                c=invert(readings(s,names))
                if len(c)!=1:continue
                unique+=1
                if not any(set(m)<=set(names) for m in minimal):minimal.append(names)
            hist.append({'observer_count':k,'unique_subsets':unique})
        for names in [('total','total_copy','a0','a0_copy'),('total','a0','a1'),POOL]:
            rows.append(evaluate(readings(s,names),s))
        suites[label]={'histogram':hist,'minimal_sufficient_subsets':[list(n) for n in minimal],'minimum_count':min(map(len,minimal),default=None),'examples':rows}
    return {'schema':'quorum_scientificum.report.v1','subsets_per_profile':2**len(POOL),'profiles':suites,'criterion':'unique compatible full state within fixed catalog; no independent validation implied','residues':[{'kind':'QUORUM_NOT_VOTE','scope':'redundant equations or observers do not establish uniqueness'}]}
