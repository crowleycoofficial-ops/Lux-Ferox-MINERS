"""Reproducible civil synthetic benchmark, including a deliberate holdout failure."""
import argparse,json,math,tempfile
from pathlib import Path
from .engine import PhysicalWorld

PANEL=dict(area=1.,width=1.,thickness=.1,fraction=.5,k1=.1,k2=.25,topology='series',heat_capacity=30000.,total_water=.04,vapor_initial=.008,T_initial=26.,T_ambient=19.,tau=600.,duration=3600.,closed=False)

def jobs():
    t=list(range(0,7201,600)); true_G=7.; C=30000.; T0=29.; Ta=19.
    y=[Ta+(T0-Ta)*math.exp(-true_G*x/C) for x in t]
    fit={'heat_capacity':C,'T_initial':T0,'T_ambient':Ta,'times':t,'temperatures':y,'train_count':8}
    bad={**fit,'temperatures':y[:8]+[v+1. for v in y[8:]]}
    return [{'model':'physical.indoor_buffer.v1','parameters':dict(PANEL)}, {'model':'physical.indoor_buffer.v1','parameters':{**PANEL,'closed':True}}, {'model':'physical.cooling_calibration.v1','parameters':fit}, {'model':'physical.cooling_calibration.v1','parameters':bad}]

def demo(path):
    w=PhysicalWorld(path); g=w.init(100); require_fresh=w.head()[1]['tick']==0
    if not require_fresh: raise ValueError('demo requires fresh world')
    w.fork('closed',g); w.fork('negative',g); j=jobs()
    r=w.run_physical('main',g,[j[0],j[2]]); c=w.run_physical('closed',g,[j[1]]); n=w.run_physical('negative',g,[j[3]])
    replay=w.run_physical('main',r['head'],[j[0],j[2]])
    states={b:w.head(b)[1] for b in ('main','closed','negative')}; results={b:[w.inspect(x) for x in s['results']] for b,s in states.items()}
    return {'schema':'physical.benchmark.v1','synthetic':True,'true_G_W_K':7.,'states':states,'results':results,'replay':replay,'integrity':w.verify(),'metrics':{'experiments':sum(len(v) for v in results.values()),'model_checks_passed':sum(r['status']=='MODEL_CHECK_PASSED' for v in results.values() for r in v),'discrepancies':sum(r['status']=='MODEL_DISCREPANCY' for v in results.values() for r in v),'residues':sum(len(s['terril']) for s in states.values()),'physical_validations':0}}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',type=Path); a=p.parse_args()
    if a.db: print(json.dumps(demo(a.db),indent=2))
    else:
        with tempfile.TemporaryDirectory() as t: print(json.dumps(demo(Path(t)/'world.db'),indent=2))
