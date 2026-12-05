import json,tempfile
from pathlib import Path
from .engine import IncertitudoWorld,MODES,COUNTS

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    w=IncertitudoWorld(root/'incertitudo.sqlite3'); g=w.init(10000); variants={}
    for i,(mode,n) in enumerate((m,n) for m in MODES for n in COUNTS):
        name=f'{mode}_{n}'; branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_incertitudo(branch,g,{'dependence':mode,'samples':n,'seed':33}); r=w.inspect(receipt['report'])
        variants[name]={'receipt':receipt,'metrics':r['metrics'],'bounds':r['bounds'],'refinement':r['refinement']}
    return {'schema':'incertitudo.benchmark.v1','variants':variants,'integrity':w.verify_incertitudo()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,allow_nan=False))
