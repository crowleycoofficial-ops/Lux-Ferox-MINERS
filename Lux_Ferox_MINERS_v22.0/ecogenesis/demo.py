import json,tempfile
from pathlib import Path
from .engine import EcoWorld,compare
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot19/request.json').read_text()); w=EcoWorld(Path(root)/'eco.sqlite3'); genesis=w.init(100); w.fork('circular',genesis)
    a=w.run_eco('main',genesis,{**p,'circular':False}); b=w.run_eco('circular',genesis,p); replay=w.run_eco('circular',b['head'],p)
    c=compare(p); assert w.inspect(a['report'])==c['linear'] and w.inspect(b['report'])==c['circular']
    return {'comparison':c,'linear_receipt':a,'circular_receipt':b,'replay':replay,'integrity':w.verify_eco()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
