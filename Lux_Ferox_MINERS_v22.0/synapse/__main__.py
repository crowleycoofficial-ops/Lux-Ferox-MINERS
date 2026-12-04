import argparse,json
from pathlib import Path
from .engine import ResearchWorld,discover,plan

def main():
    p=argparse.ArgumentParser(description='Local structured civil thermal research'); p.add_argument('--db',type=Path); s=p.add_subparsers(dest='cmd',required=True)
    s.add_parser('catalog'); i=s.add_parser('init'); i.add_argument('--budget',type=int,default=100)
    a=s.add_parser('plan'); a.add_argument('request',type=Path)
    r=s.add_parser('run'); r.add_argument('plan',type=Path); r.add_argument('--branch',default='main'); r.add_argument('--expected',required=True)
    k=s.add_parser('knowledge'); k.add_argument('--branch',default='main'); s.add_parser('verify')
    a=p.parse_args()
    if a.cmd=='catalog': out=discover()
    elif a.cmd=='plan': out=plan(**json.loads(a.request.read_text()))
    else:
        if a.db is None: p.error('--db required')
        w=ResearchWorld(a.db)
        if a.cmd=='init': out={'head':w.init(a.budget)}
        elif a.cmd=='run': out=w.research(a.branch,a.expected,json.loads(a.plan.read_text()))
        elif a.cmd=='knowledge': out=w.knowledge(a.branch)
        else: out=w.verify_research()
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
