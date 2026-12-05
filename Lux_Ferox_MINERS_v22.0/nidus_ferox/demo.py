"""Reproducible no-render demonstration using actual packaged lot 15 artifacts."""
import argparse,json,tempfile
from pathlib import Path
from .engine import World
ROOT=Path(__file__).resolve().parents[1]
def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    if (root/'nidus.sqlite3').exists(): raise ValueError('demo requires a fresh output directory; use CLI to inspect existing world')
    w=World(root/'nidus.sqlite3'); genesis=w.init(100)
    p=ROOT/'examples/lot15'; report=next(p.glob('40*.json')); baseline=w.import_morphology('main',genesis,report,p/'selected_mesh.json',p/'selected.obj'); w.fork('alternate',baseline)
    panel={'model':'thermal.panel.v1','parameters':{'width':1.,'thickness':.1,'fraction':.5,'k1':.1,'k2':.25,'cells':16,'topology':'series'}}
    rc={'model':'electronic.rc.v1','parameters':{'R':1000.,'C':1e-6,'V':1.,'duration':.005}}
    morph={'model':'morphology.regrade.v1','parameters':{'report':report.stem,'target':.65}}
    r=w.run('main',baseline,[panel,rc,morph],workers=3); replay=w.run('main',r['head'],[panel,rc,morph]);
    alt_panel={'model':panel['model'],'parameters':{**panel['parameters'],'topology':'parallel'}}; alt_morph={'model':morph['model'],'parameters':{**morph['parameters'],'target':.45}}
    alt=w.run('alternate',baseline,[alt_panel,alt_morph],workers=2)
    main_head=w.transfer('main',r['head'],'synthetic_material',{'stock':1000,'workshop':0,'terril':0},[{'source':'stock','destination':'workshop','grams':600},{'source':'workshop','destination':'terril','grams':100}]); a=w.head('main')[1]; b=w.head('alternate')[1]
    return {'schema':'nidus.benchmark.v1','corpus':'packaged synthetic lot15 + synthetic numerical experiments','genesis':genesis,'common_state':baseline,'main_head':main_head,'alternate_head':alt['head'],'main':a,'alternate':b,'main_results':[w.inspect(x) for x in a['results']],'alternate_results':[w.inspect(x) for x in b['results']],'replay':replay,'integrity':w.verify(),'metrics':{'experiments':len(a['results'])+len(b['results']),'main_terril':len(a['terril']),'alternate_terril':len(b['terril']),'main_cost_units':a['budget_spent'],'alternate_cost_units':b['budget_spent'],'main_wall_seconds':r['wall_seconds'],'alternate_wall_seconds':alt['wall_seconds'],'physical_validations':0}}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--output'); a=p.parse_args()
    if a.output: print(json.dumps(demo(a.output),indent=2,ensure_ascii=False))
    else:
        with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(t),indent=2,ensure_ascii=False))
