import json,tempfile
from pathlib import Path
from .engine import MultiscalaWorld,SCALES,fine

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    w=MultiscalaWorld(root/'multiscala.sqlite3'); g=w.init(200); variants={}
    for i,(top,profile,scale) in enumerate((t,p,s) for t in fine.TOPOLOGIES for p in fine.PROFILES for s in SCALES):
        name='_'.join((top,profile,scale)); branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_multiscala(branch,g,{'topology':top,'profile':profile,'scale':scale}); r=w.inspect(receipt['report'])
        variants[name]={'receipt':receipt,'metrics':r['metrics'],'exact_group_closure':r['exact_group_closure'],'source_sha256':r['source_sha256'],'residues':r['residues']}
    return {'schema':'multiscala.benchmark.v1','variants':variants,'integrity':w.verify_multiscala()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: print(json.dumps(demo(d),indent=2,allow_nan=False))
