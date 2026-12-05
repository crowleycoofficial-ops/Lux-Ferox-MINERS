"""Regenerate the synthetic benchmarks from the package root (python -m examples.lot201.benchmark)."""
from pathlib import Path
import json
from collections import Counter
from scalabilitas_fabrilis.engine import run as scale
from capacitas_productiva.engine import BASE,choose
from industrialisatio_systemica.engine import run,compare
ROOT=Path(__file__).resolve().parents[2]
def write(p,obj): (ROOT/p).write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
def main():
    s=scale(); caps=[]
    for name,cap in [('base',BASE),('double_forming',{**BASE,'forming_station':2}),('precision',{**BASE,'precision_station':1}),('double_test',{**BASE,'testbench':2})]:
        for h in (180,360):
            caps.append(dict(profile=name,horizon=h,**choose(8,cap,h,16000,500)))
    cases=run(); summary=dict(scenarios=len(cases),option_evaluations=sum(len(x['candidates']) for x in cases),batch_evaluations=sum(r['evaluated'] for x in cases for r in x['candidates']),selected=dict(Counter(x['winner']['option'] for x in cases)),example=compare(8,180,16000,500,80000,True,True),example_long=compare(8,360,16000,500,80000,True,True))
    write('scalabilitas_fabrilis/BENCHMARK_OFFLINE.json',s); write('capacitas_productiva/BENCHMARK_OFFLINE.json',caps); write('industrialisatio_systemica/BENCHMARK_OFFLINE.json',cases); write('examples/lot201/REPORT_OFFLINE.json',summary)
    print({k:v for k,v in summary.items() if not k.startswith('example')}); print([(x['profile'],x['horizon'],x['best']['units'],x['best']['schedule']['duration_min']) for x in caps])
if __name__=='__main__': main()
