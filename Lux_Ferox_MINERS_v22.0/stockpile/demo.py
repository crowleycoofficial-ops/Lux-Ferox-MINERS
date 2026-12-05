"""Synthetic end-to-end integration, not a physical validation."""
from pathlib import Path
import tempfile,json
import registry
from concentrator import engine as c
from blast_furnace import engine as f
from refinery import engine as r
from alloy_lab import engine as a
from . import engine as s
ROOT=Path(__file__).resolve().parents[1]
def prepare(root):
    root=Path(root); e=ROOT/'examples'; fd=e/'lot08/declarations.json'; rd=e/'lot09/declarations.json'; ad=e/'lot10/declarations.json'
    registry.ingest((e/'lot08/demo.batch.json').read_bytes(),root/'reg')
    cp=c.run(root/'c',root/'reg')['snapshot']; fp=f.run(cp,root/'f',fd)['snapshot']; rp=r.run(fp,cp,root/'r',fd,rd)['snapshot']; ap=a.run(rp,fp,cp,root/'a',fd,rd,ad)['snapshot']
    return ap,rp,fp,cp,fd,rd,ad

def demo(root):
    root=Path(root); paths=prepare(root); db=root/'stock.db'; first=s.ingest(db,*paths); second=s.ingest(db,*paths); sid=first['snapshot_id']; cond=f.read(paths[0])['studies'][0]['declaration']['conditions']
    q=s.search(db,sid,kind='property',quantity='conductivity_W_mK',unit='W/(m·K)',conditions=cond,maximum='0.13')
    return {'corpus':'synthetic','first':first,'replay_new_entries':second['new_entries'],'replay_new_snapshots':second['new_snapshots'],'query':{'quantity':'conductivity_W_mK','unit':'W/(m·K)','conditions':cond,'maximum':'0.13','results':[x['payload'] for x in q]},'integrity_errors':s.verify(db),'scientifically_validated':0}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
