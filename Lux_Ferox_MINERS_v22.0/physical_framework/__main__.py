import argparse,json
from pathlib import Path
from .engine import PhysicalWorld
from .models import CATALOG
import registry

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',type=Path,required=True); s=p.add_subparsers(dest='command',required=True)
    i=s.add_parser('init'); i.add_argument('--budget',type=int,default=100)
    h=s.add_parser('head'); h.add_argument('--branch',default='main')
    f=s.add_parser('fork'); f.add_argument('name'); f.add_argument('state')
    r=s.add_parser('run'); r.add_argument('jobs',type=Path); r.add_argument('--branch',default='main'); r.add_argument('--expected',required=True); r.add_argument('--workers',type=int,default=2)
    s.add_parser('verify'); s.add_parser('catalog'); q=s.add_parser('inspect'); q.add_argument('id')
    a=p.parse_args(); w=PhysicalWorld(a.db)
    if a.command=='init': out={'head':w.init(a.budget)}
    elif a.command=='head': out=w.head(a.branch)
    elif a.command=='fork': out={'head':w.fork(a.name,a.state)}
    elif a.command=='run':
        if a.jobs.stat().st_size>1024*1024: p.error('jobs file too large')
        out=w.run_physical(a.branch,a.expected,registry.load(a.jobs.read_bytes()),a.workers)
    elif a.command=='verify': out=w.verify()
    elif a.command=='inspect': out=w.inspect(a.id)
    else: out=CATALOG
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
