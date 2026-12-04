import json,tempfile
from pathlib import Path
from .engine import NooWorld,compare,POLICIES
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot21/request.json').read_text()); w=NooWorld(Path(root)/'noo.sqlite3'); g=w.init(200)
    receipts={}; metrics={}
    for policy in POLICIES:
        branch='main' if policy=='central' else policy
        if branch!='main': w.fork(branch,g)
        receipts[policy]=w.run_noo(branch,g,{**p,'policy':policy}); metrics[policy]=w.inspect(receipts[policy]['report'])['metrics']
    replay=w.run_noo('stigmergic',receipts['stigmergic']['head'],p)
    return {'comparison':compare(p,list(range(10))),'metrics_seed42':metrics,'receipts':receipts,'replay':replay,'integrity':w.verify_noo()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
