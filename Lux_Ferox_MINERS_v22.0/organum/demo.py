import json,tempfile
from pathlib import Path
from .engine import OrganumWorld, compute
ROOT=Path(__file__).resolve().parents[1]

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    p=json.loads((ROOT/'examples/lot28/request.json').read_text()); w=OrganumWorld(root/'organum.sqlite3'); g=w.init(2000); cache=compute.Cache(root/'thermal-cache.sqlite3')
    variants={'main':p,'single':{**p,'material':{**p['material'],'policy':'single'}},'cold':{**p,'material':{**p['material'],'heat':{**p['material']['heat'],'source_K':300}}},'shortfall':{**p,'electric_budget_J':8000000}}
    out={}
    for branch,q in variants.items():
        if branch!='main': w.fork(branch,g)
        receipt=w.run_organum(branch,g,q,cache); r=w.inspect(receipt['report']); out[branch]={'receipt':receipt,'report':r}
    replay=w.run_organum('main',out['main']['receipt']['head'],p,cache)
    return {'schema':'organum.benchmark.v1','variants':out,'replay':replay,'integrity':w.verify_organum(),'cache_entries':cache.count()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,ensure_ascii=False))
