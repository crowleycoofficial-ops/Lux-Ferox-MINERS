import json,tempfile
from pathlib import Path
from .engine import MorphodynamicaWorld,TOPOLOGIES,PROFILES

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    w=MorphodynamicaWorld(root/'morphodynamica.sqlite3'); g=w.init(200)
    variants={}
    for i,(top,profile) in enumerate((t,p) for p in PROFILES for t in TOPOLOGIES):
        name=top+'_'+profile; branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_morphodynamica(branch,g,{'topology':top,'profile':profile})
        variants[name]={'receipt':receipt,'report':w.inspect(receipt['report'])}
    first=variants['path_gradient']['receipt']; replay=w.run_morphodynamica('main',first['head'],{'topology':'path','profile':'gradient'})
    return {'schema':'morphodynamica.benchmark.v1','variants':variants,'integrity':w.verify_morphodynamica(),'replay':replay}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,allow_nan=False))
