"""Reproducible, offline integration demo; all inputs are synthetic."""
from pathlib import Path
import tempfile,json
import registry
from concentrator import engine as c
from blast_furnace import engine as f
from refinery import engine as r
from . import engine as a
ROOT=Path(__file__).resolve().parents[1]

def demo(root):
    root=Path(root); e=ROOT/'examples'; fd=e/'lot08/declarations.json'; rd=e/'lot09/declarations.json'; ad=e/'lot10/declarations.json'
    registry.ingest((e/'lot08/demo.batch.json').read_bytes(),root/'reg')
    cp=c.run(root/'c',root/'reg')['snapshot']; fp=f.run(cp,root/'f',fd)['snapshot']; rp=r.run(fp,cp,root/'r',fd,rd)['snapshot']; result=a.run(rp,fp,cp,root/'a',fd,rd,ad,root/'q.db'); again=a.run(rp,fp,cp,root/'a',fd,rd,ad,root/'q.db')
    obj=f.read(result['snapshot']); return {'corpus':'synthetic','metrics':result['metrics'],'outbox_first':result['outbox_inserted'],'outbox_replay':again['outbox_inserted'],'verified_replay':a.verify(result['snapshot'],rp,fp,cp,fd,rd,ad),'variants':[{k:v[k] for k in ('phase_1_fraction','topology','prediction','state')} for s in obj['studies'] for v in s['variants']]}
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2))
