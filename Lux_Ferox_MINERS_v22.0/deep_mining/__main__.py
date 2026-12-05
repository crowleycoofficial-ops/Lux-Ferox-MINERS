import argparse,json,sys
from .engine import Deep
from .adapters import BASE,DEFERRED

def main():
 p=argparse.ArgumentParser(); p.add_argument('--store',required=True); s=p.add_subparsers(dest='cmd',required=True)
 s.add_parser('sources'); a=s.add_parser('add'); a.add_argument('source',choices=BASE); a.add_argument('query'); a.add_argument('--limit',type=int,default=10); a.add_argument('--pages',type=int,default=3)
 a=s.add_parser('run'); a.add_argument('id'); a.add_argument('--online',action='store_true'); a.add_argument('--max-requests',type=int,default=1); a.add_argument('--timeout',type=int,default=10)
 a=s.add_parser('document'); a.add_argument('id',type=int); a.add_argument('--online',action='store_true')
 a=s.add_parser('search'); a.add_argument('query'); a=s.add_parser('records'); a.add_argument('--route',choices=['ore','tailings']); s.add_parser('verify'); s.add_parser('campaigns'); s.add_parser('prospects'); s.add_parser('events')
 x=p.parse_args(); e=None
 try:
  e=Deep(x.store)
  if x.cmd=='sources': r={'adapters':BASE,'pending':DEFERRED}
  elif x.cmd=='add': r={'id':e.add(x.source,x.query,x.limit,x.pages)}
  elif x.cmd=='run': r=e.run(x.id,x.online,x.max_requests,x.timeout)
  elif x.cmd=='document': r=e.document(x.id,x.online)
  elif x.cmd=='search': r=e.search(x.query)
  elif x.cmd=='records': r=e.records(x.route)
  elif x.cmd=='verify': r={'errors':e.verify()}
  else: r=[dict(z) for z in e.db.execute('SELECT * FROM '+{'campaigns':'campaigns','prospects':'candidates','events':'acquisitions'}[x.cmd])]
  print(json.dumps(r,ensure_ascii=False,indent=2)); return int(isinstance(r,dict) and (bool(r.get('errors')) or r.get('status')=='error' or any(z['status']=='error' for z in r.get('results',[]))))
 except Exception as e1: print(str(e1),file=sys.stderr); return 1
 finally:
  if e: e.close()
if __name__=='__main__': sys.exit(main())
