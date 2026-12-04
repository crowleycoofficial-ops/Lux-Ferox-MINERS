import argparse,json
from pathlib import Path
from .engine import World
from .models import CATALOG
import registry

def main():
    p=argparse.ArgumentParser(description='NIDUS headless local CLI'); p.add_argument('--db',required=True); sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('init'); q.add_argument('--budget',type=int,default=100)
    q=sub.add_parser('head'); q.add_argument('branch')
    q=sub.add_parser('inspect'); q.add_argument('id')
    q=sub.add_parser('fork'); q.add_argument('branch'); q.add_argument('at')
    q=sub.add_parser('import-morphology'); q.add_argument('branch'); q.add_argument('expected'); q.add_argument('report'); q.add_argument('mesh'); q.add_argument('obj')
    q=sub.add_parser('run'); q.add_argument('branch'); q.add_argument('expected'); q.add_argument('jobs'); q.add_argument('--workers',type=int,default=2)
    sub.add_parser('verify'); sub.add_parser('catalog'); a=p.parse_args(); w=World(a.db)
    if a.cmd=='init': result=w.init(a.budget)
    elif a.cmd=='head': result=w.head(a.branch)
    elif a.cmd=='inspect': result=w.inspect(a.id)
    elif a.cmd=='fork': result=w.fork(a.branch,a.at)
    elif a.cmd=='import-morphology': result=w.import_morphology(a.branch,a.expected,a.report,a.mesh,a.obj)
    elif a.cmd=='run': result=w.run(a.branch,a.expected,registry.load(Path(a.jobs).read_bytes()),a.workers)
    elif a.cmd=='verify': result=w.verify()
    else: result=CATALOG
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__': main()
