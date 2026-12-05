"""Regenerate from root: python -m examples.lot204.benchmark."""
import json
from pathlib import Path
from itertools import product
from circulatio_materiae.engine import balance
from symbiosis_energetica.engine import heat_balance
from metabolismus_industrialis.engine import run,choose
ROOT=Path(__file__).resolve().parents[2]
def write(p,x): (ROOT/p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def main():
    m=[balance(p,g,n,r,q) for p,(g,n),q,r in product((0,375,1125),((1875,1500),(1667,1500)),(False,True),(False,True)) if not r or q]
    h=[heat_balance(p,d,t,55,r) for p,d,t,r in product((60,90,270),(60,180),(40,65,80),(False,True))]
    cases=run(); variants={name:choose(6500,450,True,80,*flags) for name,flags in [('linear',(False,False)),('material',(True,False)),('heat',(False,True)),('integrated',(True,True))]}
    for p,x in [('circulatio_materiae/BENCHMARK_OFFLINE.json',m),('symbiosis_energetica/BENCHMARK_OFFLINE.json',h),('metabolismus_industrialis/BENCHMARK_OFFLINE.json',cases)]: write(p,x)
    summary=dict(material_cases=len(m),heat_cases=len(h),scenarios=len(cases),complete_plans=sum(x['complete_plans'] for x in cases),transitions=sum(x['transitions'] for x in cases),full_service=sum(x['winner']['totals']['units']==9 for x in cases),variants=variants)
    write('examples/lot204/REPORT_OFFLINE.json',summary)
    print({k:v for k,v in summary.items() if k!='variants'}); print({k:v['winner']['totals'] for k,v in variants.items()})
if __name__=='__main__': main()
