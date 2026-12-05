import json,tempfile
from pathlib import Path
from .engine import InventioWorld,DESIGNS,HYPOTHESES

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    w=InventioWorld(root/'inventio.sqlite3'); g=w.init(100); variants={}
    for i,(design,truth) in enumerate((d,h) for d in DESIGNS for h in HYPOTHESES):
        name=f'{design}_{truth}'; branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_inventio(branch,g,{'design':design,'truth':truth,'seed':34}); r=w.inspect(receipt['report'])
        variants[name]={'receipt':receipt,'metrics':r['metrics'],'posterior':r['posterior'],'observations':r['observations']}
    return {'schema':'inventio.benchmark.v1','variants':variants,'integrity':w.verify_inventio()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,allow_nan=False))
