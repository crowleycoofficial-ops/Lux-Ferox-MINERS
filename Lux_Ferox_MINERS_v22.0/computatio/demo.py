import json,tempfile,tracemalloc,statistics
from pathlib import Path
from .engine import run,Cache
ROOT=Path(__file__).resolve().parents[1]

def demo(request,repeats=5):
    scenarios=('sequential','threads','cached_sequential','cached_threads','warm_cache')
    out={}; reference=None
    for mode in scenarios:
        observations=[]; memories=[]
        for _ in range(repeats):
            with tempfile.TemporaryDirectory() as d:
                c=Cache(Path(d)/'cache.db'); strategy='cached_threads' if mode=='warm_cache' else mode
                if mode=='warm_cache': run(request,strategy,c)
                r=run(request,strategy,c)
                if reference is None: reference=r['result_sha256']
                assert r['result_sha256']==reference
                observations.append(r)
            # Separate profiling run: tracemalloc perturbs timing; Python allocations only.
            with tempfile.TemporaryDirectory() as d:
                c=Cache(Path(d)/'cache.db')
                if mode=='warm_cache': run(request,strategy,c)
                tracemalloc.start()
                try:
                    run(request,strategy,c); memories.append(tracemalloc.get_traced_memory()[1])
                finally: tracemalloc.stop()
        out[mode]={'report':{k:v for k,v in observations[0].items() if k!='measurements'},'wall_ns_median':statistics.median(r['measurements']['wall_ns'] for r in observations),'cpu_ns_median':statistics.median(r['measurements']['process_cpu_ns'] for r in observations),'python_peak_bytes_median':statistics.median(memories),'repeats':repeats}
    return {'schema':'computatio.benchmark.v1','scenarios':out,'all_output_hashes_equal':True,'energy_measured':False}
if __name__=='__main__': print(json.dumps(demo(json.loads((ROOT/'examples/lot27/request.json').read_text())),indent=2))
