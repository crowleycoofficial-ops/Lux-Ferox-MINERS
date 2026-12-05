import json,tempfile
from pathlib import Path
from .engine import BioWorld,compare
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot20/request.json').read_text()); w=BioWorld(Path(root)/'bio.sqlite3'); g=w.init(200)
    results={}
    for name,params in [('main',{**p,'recycle':False}),('circular',p),('ample_control',{**p,'energy':1200,'recycle':False}),('ample_circular',{**p,'energy':1200}),('unshocked',{**p,'shock_tick':0})]:
        if name!='main': w.fork(name,g)
        results[name]=w.run_bio(name,g,params)
    replay=w.run_bio('circular',results['circular']['head'],p)
    return {'comparison':compare(p),'ample_comparison':compare({**p,'energy':1200}),'unshocked':w.inspect(results['unshocked']['report']),'receipts':results,'replay':replay,'integrity':w.verify_bio()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
