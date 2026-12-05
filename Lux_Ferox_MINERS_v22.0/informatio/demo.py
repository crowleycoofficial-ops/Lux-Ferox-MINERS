import json,tempfile,time
from pathlib import Path
from .engine import InformatioWorld,POLICIES,run
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    p=json.loads((ROOT/'examples/lot26/request.json').read_text()); w=InformatioWorld(Path(root)/'information.sqlite3'); g=w.init(2000); receipts={}; reports={}
    for policy in POLICIES:
        b='main' if policy=='raw' else policy
        if b!='main': w.fork(b,g)
        receipts[policy]=w.run_information(b,g,{**p,'policy':policy}); reports[policy]=w.inspect(receipts[policy]['report'])
    return {'reports':reports,'receipts':receipts,'replay':w.run_information('quantized',receipts['quantized']['head'],p),'integrity':w.verify_information()}
def timing(p,repeats=30):
    out={}
    for policy in POLICIES:
        wall=time.perf_counter_ns(); cpu=time.process_time_ns()
        for _ in range(repeats): run({**p,'policy':policy})
        out[policy]={'runs':repeats,'wall_ns_total':time.perf_counter_ns()-wall,'process_cpu_ns_total':time.process_time_ns()-cpu}
    return out
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
