import argparse,json,sys
from .engine import Engine
from .sources import SOURCES

def main():
    p=argparse.ArgumentParser(description='Lux Ferox mining infrastructure 1.2'); p.add_argument('--store',required=True)
    s=p.add_subparsers(dest='cmd',required=True)
    s.add_parser('sources'); a=s.add_parser('add'); a.add_argument('source',choices=SOURCES); a.add_argument('query'); a.add_argument('--limit',type=int,default=10); a.add_argument('--interval',type=int,default=3600)
    a=s.add_parser('tick'); a.add_argument('--online',action='store_true'); a.add_argument('--max-jobs',type=int,default=5); a.add_argument('--timeout',type=int,default=10)
    a=s.add_parser('export'); a.add_argument('route',choices=['ore','tailings']); s.add_parser('stats'); s.add_parser('verify'); s.add_parser('jobs')
    x=p.parse_args(); e=None
    try:
        if x.cmd=='sources': result=SOURCES
        else:
            e=Engine(x.store)
            if x.cmd=='add': result={'job':e.add(x.source,x.query,x.limit,x.interval)}
            elif x.cmd=='tick': result=e.tick(x.online,x.max_jobs,x.timeout)
            elif x.cmd=='export': result=e.export(x.route)
            elif x.cmd=='stats': result=e.stats()
            elif x.cmd=='jobs': result=[dict(r) for r in e.db.execute('SELECT id,source,query,n,interval,due,failures,snapshot FROM jobs ORDER BY due')]
            else:
                errors=e.verify(); print(json.dumps({'valid':not errors,'errors':errors})); return int(bool(errors))
        print(json.dumps(result,ensure_ascii=False,indent=2)); return int(x.cmd=='tick' and any(r['status']=='error' for r in result.get('results',[])))
    except Exception as exc: print(str(exc),file=sys.stderr); return 1
    finally:
        if e: e.close()
if __name__=='__main__': sys.exit(main())
