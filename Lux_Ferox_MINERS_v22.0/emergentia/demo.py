import json,tempfile
from pathlib import Path
from .engine import EmergentiaWorld,P

def demo(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True);w=EmergentiaWorld(root/'emergentia.sqlite3');g=w.init(10)
    a=w.run_emergentia('main',g,P);b=w.run_emergentia('main',a['head'],P)
    return {'schema':'emergentia.benchmark.v1','receipt':a,'repeat_receipt':b,'report':w.inspect(a['report']),'integrity':w.verify_emergentia()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:print(json.dumps(demo(d),indent=2,allow_nan=False))
