import json,tempfile
from pathlib import Path
from .engine import MorphostasisWorld,P
def demo(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    w=MorphostasisWorld(root/'morphostasis.sqlite3');g=w.init(10)
    a=w.run_morphostasis('main',g,P)
    b=w.run_morphostasis('main',a['head'],P)
    return {'receipt':a,'repeat_receipt':b,'report':w.inspect(a['report']),'integrity':w.verify_morphostasis()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:print(json.dumps(demo(d),indent=2,allow_nan=False))
