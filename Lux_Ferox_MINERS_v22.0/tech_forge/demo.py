import json,tempfile
from pathlib import Path
from stockpile import demo as sd, engine as s
from blast_furnace import engine as f
from . import engine as e
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    root=Path(root); paths=sd.prepare(root); db=root/'stock.db'; sid=s.ingest(db,*paths)['snapshot_id']; req=ROOT/'examples/lot12/request.json'; out=root/'outbox.db'
    first=e.run(db,sid,req,root/'forge',out); second=e.run(db,sid,req,root/'forge',out); result=f.read(first['snapshot'])
    return {'corpus':'synthetic','metrics':result['metrics'],'outbox_first':first['outbox_inserted'],'outbox_replay':second['outbox_inserted'],'verified':e.verify(first['snapshot'],db,sid,req),'dossiers':result['dossiers']}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
