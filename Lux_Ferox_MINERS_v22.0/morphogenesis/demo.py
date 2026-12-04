from pathlib import Path
import json, tempfile, argparse
from virtual_labs import demo as vd, engine as ve
from blast_furnace import engine as f
from .engine import run

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True); args=vd.prepare(root); up=ve.run(*args,root/'labs',root/'lab.db'); a=run(up['snapshot'],root/'morphology',root/'morphology.db'); b=run(up['snapshot'],root/'morphology',root/'morphology.db'); r=f.read(a['snapshot']); s=r['search']; m=f.read(a['mesh']); selected=next(x for x in s['candidates'] if x['id']==s['selected_id']); return {'corpus':'synthetic','result':r,'metrics':{'candidates':len(s['candidates']),'families':len(set(x['genome']['family'] for x in s['candidates'])),'pareto':len(s['front_ids']),'residues':len(r['terril']),'receipts_first':a['inserted'],'receipts_replay':b['inserted'],'same_snapshot':a['sha256']==b['sha256'],'vertices':len(m['vertices']),'faces':len(m['faces']),'edge_manifold_closed':m['edge_manifold_closed'],'selected':selected,'physical_validations':0},'artifacts':a}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--output'); a=p.parse_args()
    if a.output: print(json.dumps(demo(a.output),indent=2,ensure_ascii=False))
    else:
        with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
