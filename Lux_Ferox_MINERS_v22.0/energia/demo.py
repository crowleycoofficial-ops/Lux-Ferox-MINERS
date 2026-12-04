import json,tempfile
from pathlib import Path
from .engine import EnergiaWorld,POLICIES
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot24/request.json').read_text()); w=EnergiaWorld(Path(root)/'energia.sqlite3'); g=w.init(1000); receipts={}; reports={}
    for policy in POLICIES:
        branch='main' if policy=='baseline' else policy
        if branch!='main': w.fork(branch,g)
        receipts[policy]=w.run_energia(branch,g,{**p,'policy':policy}); reports[policy]=w.inspect(receipts[policy]['report'])
    return {'reports':reports,'receipts':receipts,'replay':w.run_energia('storage',receipts['storage']['head'],p),'integrity':w.verify_energia()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
