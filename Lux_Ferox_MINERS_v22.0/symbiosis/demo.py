import json,tempfile
from pathlib import Path
from .engine import SymbiosisWorld,organum,POLICIES
ROOT=Path(__file__).resolve().parents[1]

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    p=json.loads((ROOT/'examples/lot29/request.json').read_text()); w=SymbiosisWorld(root/'symbiosis.sqlite3'); g=w.init(2000); cache=organum.compute.Cache(root/'thermal-cache.sqlite3')
    variants={k:{**p,'organum':{**p['organum'],'material':{**p['organum']['material'],'heat':{**p['organum']['material']['heat'],'policy':k}}}} for k in POLICIES}
    variants['no_collection']={**p,'collection_permille':[0,0]}; variants['shortfall']={**p,'organum':{**p['organum'],'electric_budget_J':6000000}}
    out={}
    for i,(name,q) in enumerate(variants.items()):
        branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_symbiosis(branch,g,q,cache); out[name]={'receipt':receipt,'report':w.inspect(receipt['report'])}
    replay=w.run_symbiosis('main',out['baseline']['receipt']['head'],variants['baseline'],cache)
    return {'schema':'symbiosis.benchmark.v1','variants':out,'replay':replay,'integrity':w.verify_symbiosis(),'cache_entries':cache.count()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,ensure_ascii=False,allow_nan=False))
