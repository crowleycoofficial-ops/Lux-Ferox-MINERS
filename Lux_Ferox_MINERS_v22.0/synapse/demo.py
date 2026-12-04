"""Three contradictory hypotheses and a controlled boundary-condition experiment."""
import json,tempfile,argparse
from pathlib import Path
from .engine import ResearchWorld,plan
from physical_framework.demo import PANEL

FIXED={'width':1.,'thickness':.1,'fraction':.5,'k1':.1,'k2':.25,'cells':16}

def demo(path):
    w=ResearchWorld(path); g=w.init(100)
    if w.head()[1]['tick']!=0: raise ValueError('fresh world required')
    w.fork('boundary',g)
    plans=[plan('laminate_orientation',FIXED),plan('laminate_orientation',FIXED,'increase'),plan('laminate_orientation',FIXED,min_effect=.5)]
    runs=[]; head=g
    for p in plans:
        r=w.research('main',head,p); runs.append(r); head=r['head']
    r=w.research('boundary',g,plan('indoor_boundary',{k:v for k,v in PANEL.items() if k!='closed'})); runs.append(r)
    replay=w.research('main',head,plans[0]); states={b:w.head(b)[1] for b in ('main','boundary')}
    return {'schema':'synapse.benchmark.v1','synthetic':True,'runs':runs,'replay':replay,'knowledge':{b:w.knowledge(b) for b in states},'integrity':w.verify_research(),'metrics':{'assessments':len(runs),'new_solver_results':sum(r['new_results'] for r in runs),'cost_units':sum(r['cost_units'] for r in runs),'residues':sum(len(s['terril']) for s in states.values()),'verdicts':{v:sum(r['assessment']['verdict']==v for r in runs) for v in ('SUPPORTED_IN_MODEL','CONTRADICTED_IN_MODEL','INCONCLUSIVE_EFFECT','INCONCLUSIVE_NUMERICAL_CONTROL')},'physical_validations':0}}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',type=Path); a=p.parse_args()
    if a.db: print(json.dumps(demo(a.db),indent=2,ensure_ascii=False))
    else:
        with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(Path(t)/'world.db'),indent=2,ensure_ascii=False))
