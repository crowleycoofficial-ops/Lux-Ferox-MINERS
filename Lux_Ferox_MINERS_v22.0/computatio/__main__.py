import argparse,json
from pathlib import Path
from .engine import run,Cache,MODES
from .demo import demo

def main():
    p=argparse.ArgumentParser(); p.add_argument('request'); p.add_argument('--mode',choices=MODES,default='sequential'); p.add_argument('--cache'); p.add_argument('--benchmark',action='store_true'); a=p.parse_args()
    path=Path(a.request)
    if path.stat().st_size>131072: p.error('request too large')
    req=json.loads(path.read_text()); print(json.dumps(demo(req) if a.benchmark else run(req,a.mode,Cache(a.cache) if a.cache else None),indent=2))
if __name__=='__main__': main()
