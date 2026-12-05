import json,tempfile
from pathlib import Path
from .engine import CollectivaWorld,compare,POLICIES
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot22/request.json').read_text()); w=CollectivaWorld(Path(root)/'collectiva.sqlite3'); g=w.init(200)
    receipts={}; metrics={}
    for policy in POLICIES:
        branch='main' if policy=='central' else policy
        if branch!='main': w.fork(branch,g)
        receipts[policy]=w.run_collectiva(branch,g,{**p,'policy':policy}); metrics[policy]=w.inspect(receipts[policy]['report'])['metrics']
    replay=w.run_collectiva('adaptive',receipts['adaptive']['head'],p)
    return {'comparison':compare(p,list(range(10))),'metrics_seed42':metrics,'receipts':receipts,'replay':replay,'integrity':w.verify_collectiva()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
