import json,tempfile
from pathlib import Path
from .engine import FormalisWorld

def demo(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True);w=FormalisWorld(root/'formalis.sqlite3');g=w.init(10)
    a=w.run_formalis('main',g,{'suite':'fixed_civil_v1'});b=w.run_formalis('main',a['head'],{'suite':'fixed_civil_v1'})
    return {'schema':'formalis.benchmark.v1','receipt':a,'repeat_receipt':b,'report':w.inspect(a['report']),'integrity':w.verify_formalis()}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:print(json.dumps(demo(d),indent=2,allow_nan=False))
