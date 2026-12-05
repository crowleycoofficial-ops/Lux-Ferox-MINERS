import argparse,json,sys
from pathlib import Path
from .engine import Industrial
from .sources import ACTIVE,MANUAL
from .assay import characterize

def main():
 p=argparse.ArgumentParser(); p.add_argument('--store',required=True); s=p.add_subparsers(dest='cmd',required=True)
 s.add_parser('sources'); a=s.add_parser('add'); a.add_argument('source',choices=ACTIVE); a.add_argument('query'); a.add_argument('--limit',type=int,default=10); a.add_argument('--pages',type=int,default=3)
 a=s.add_parser('tick'); a.add_argument('--online',action='store_true'); a.add_argument('--workers',type=int,default=4); a.add_argument('--max-requests',type=int,default=8); a.add_argument('--daily',type=int,default=40); a.add_argument('--timeout',type=int,default=10)
 a=s.add_parser('import'); a.add_argument('source',choices=(*ACTIVE,*MANUAL,'local')); a.add_argument('format',choices=['pdf','xml','csv','text']); a.add_argument('path'); a.add_argument('--locator',required=True); a.add_argument('--license',default='UNKNOWN')
 a=s.add_parser('import-deep'); a.add_argument('root'); a.add_argument('document',type=int)
 a=s.add_parser('assay'); a.add_argument('id'); a=s.add_parser('search'); a.add_argument('query'); a=s.add_parser('show'); a.add_argument('id')
 for name in ('jobs','attempts','notices','documents','assays','verify'): s.add_parser(name)
 x=p.parse_args(); e=None
 try:
  e=Industrial(x.store)
  if x.cmd=='sources': r={'active':ACTIVE,'manual':MANUAL,'epo':'external bearer token required','nvidia_siggraph':'Crossref candidates only'}
  elif x.cmd=='add': r={'id':e.add(x.source,x.query,x.limit,x.pages)}
  elif x.cmd=='tick': r=e.tick(x.online,x.workers,x.max_requests,x.daily,x.timeout)
  elif x.cmd=='import':
   path=Path(x.path)
   if path.stat().st_size>24*1024*1024: raise ValueError('oversize')
   r={'id':e.import_bytes(x.source,x.locator,x.license,x.format,path.read_bytes())}
  elif x.cmd=='import-deep': r={'id':e.import_deep(x.root,x.document)}
  elif x.cmd=='assay': r=characterize(e,x.id)
  elif x.cmd=='search': r=[dict(z) for z in e.db.execute("SELECT id,snippet(assay_index,1,'[',']','…',20) excerpt FROM assay_index WHERE assay_index MATCH ? LIMIT 50",(x.query,))]
  elif x.cmd=='show':
   row=e.db.execute('SELECT hash FROM assays WHERE id=?',(x.id,)).fetchone()
   if not row: raise ValueError('unknown assay')
   r=json.loads((e.blobs/row[0]).read_bytes())
  elif x.cmd=='verify': r={'errors':e.verify()}
  else: r=[dict(z) for z in e.db.execute('SELECT * FROM '+x.cmd+' ORDER BY rowid')]
  print(json.dumps(r,ensure_ascii=False,indent=2)); return int(isinstance(r,dict) and (bool(r.get('errors')) or r.get('status')=='FAILED' or any(z['state']=='error' for z in r.get('results',[]))))
 except Exception as exc: print(type(exc).__name__+': '+str(exc),file=sys.stderr); return 1
 finally:
  if e: e.close()
if __name__=='__main__': sys.exit(main())
