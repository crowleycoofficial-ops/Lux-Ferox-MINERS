import json,tempfile,time,statistics
from pathlib import Path
from .engine import HeuristicaWorld,METHODS,HYPOTHESES,TIMES,solve

def demo(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    w=HeuristicaWorld(root/'heuristica.sqlite3'); g=w.init(100); variants={}
    for i,(m,n) in enumerate((m,n) for m,ns in METHODS.items() for n in ns):
        name=f'{m}_{n}'; branch='main' if i==0 else name
        if i: w.fork(branch,g)
        receipt=w.run_heuristica(branch,g,{'method':m,'resolution':n}); r=w.inspect(receipt['report'])
        variants[name]={'receipt':receipt,'metrics':r['metrics'],'observations':r['observations']}
    return {'schema':'heuristica.benchmark.v1','variants':variants,'integrity':w.verify_heuristica()}

def timings(repetitions=25):
    results={}
    for m,ns in METHODS.items():
        for n in ns:
            samples=[]
            for _ in range(repetitions):
                start=time.process_time_ns()
                for c,g in HYPOTHESES.values():
                    for t in TIMES: solve(m,n,c,g,t)
                samples.append(time.process_time_ns()-start)
            results[f'{m}_{n}']={'median_cpu_ns_per_six_solves':statistics.median(samples),'repetitions':repetitions}
    return results

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        r=demo(d); r['timings']=timings(); print(json.dumps(r,indent=2,allow_nan=False))
