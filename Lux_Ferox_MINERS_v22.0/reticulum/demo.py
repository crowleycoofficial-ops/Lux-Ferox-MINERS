import json,tempfile
from pathlib import Path
from .engine import ReticulumWorld,sym,TOPOLOGIES,SCENARIOS
ROOT=Path(__file__).resolve().parents[1]

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    p=json.loads((ROOT/'examples/lot30/request.json').read_text()); w=ReticulumWorld(root/'reticulum.sqlite3'); g=w.init(2000); cache=sym.organum.compute.Cache(root/'thermal-cache.sqlite3')
    variants={}
    for i,(top,scenario) in enumerate((t,s) for s in SCENARIOS for t in TOPOLOGIES):
        name=top+'_'+scenario; branch='main' if i==0 else name
        if i: w.fork(branch,g)
        q={**p,'topology':top,'scenario':scenario}; receipt=w.run_reticulum(branch,g,q,cache)
        variants[name]={'receipt':receipt,'report':w.inspect(receipt['report'])}
    # Descriptive comparison, not a search/optimizer. Capacity is a separate criterion.
    comparison={}
    for s in SCENARIOS:
        entries={t:variants[t+'_'+s]['report'] for t in TOPOLOGIES}
        vectors={t:[r['metrics']['backup_J'],r['metrics']['unmet_J'],30000 if t=='buffered' else 0] for t,r in entries.items()}
        comparison[s]={'criteria_min':['backup_J','unmet_J','buffer_capacity_J'],'vectors':vectors,'nondominated':[t for t,v in vectors.items() if not any(all(a<=b for a,b in zip(u,v)) and any(a<b for a,b in zip(u,v)) for k,u in vectors.items() if k!=t)]}
    first=variants['isolated_normal']['receipt']; replay=w.run_reticulum('main',first['head'],{**p,'topology':'isolated','scenario':'normal'},cache)
    return {'schema':'reticulum.benchmark.v1','variants':variants,'comparison':comparison,'integrity':w.verify_reticulum(),'replay':replay,'cache_entries':cache.count()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,ensure_ascii=False,allow_nan=False))
