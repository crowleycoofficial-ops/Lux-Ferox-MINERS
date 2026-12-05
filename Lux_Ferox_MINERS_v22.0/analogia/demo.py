import json,tempfile
from pathlib import Path
from .engine import AnalogiaWorld,P

def demo(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True);w=AnalogiaWorld(root/'analogia.sqlite3');g=w.init(10)
    a=w.run_analogia('main',g,P);b=w.run_analogia('main',a['head'],P)
    return {'schema':'analogia.benchmark.v1','receipt':a,'repeat_receipt':b,'report':w.inspect(a['report']),'integrity':w.verify_analogia()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:print(json.dumps(demo(d),indent=2,allow_nan=False))
