from pathlib import Path
import tempfile,json
from stockpile import demo as sd,engine as s
from tech_forge import engine as forge
from digital_workshops import engine as w
from blast_furnace import engine as f
from .engine import run
ROOT=Path(__file__).resolve().parents[1]
def prepare(root):
    root=Path(root); paths=sd.prepare(root); db=root/'stock.db'; sid=s.ingest(db,*paths)['snapshot_id']; req=ROOT/'examples/lot12/request.json'; out=root/'forge-outbox.db'; p=forge.run(db,sid,req,root/'forge',out)['snapshot']; ws=w.consume(db,sid,req,p,out,root/'workshops',root/'workshop-receipts.db')['snapshot']; return (db,sid,req,p,out,ws)
def demo(root):
    root=Path(root); args=prepare(root); a=run(*args,root/'labs',root/'lab-ledger.db'); b=run(*args,root/'labs',root/'lab-ledger.db'); report=f.read(a['snapshot']); return {'corpus':'synthetic','metrics':a['metrics'],'receipts_first':a['receipts_inserted'],'receipts_replay':b['receipts_inserted'],'same_snapshot':a['sha256']==b['sha256'],'results':report['results'],'environment':report['environment'],'scene_sha256':a['scene_sha256'],'mesh_sha256':a['mesh_sha256']}
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--output'); a=p.parse_args()
    if a.output: print(json.dumps(demo(a.output),indent=2,ensure_ascii=False))
    else:
        with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
