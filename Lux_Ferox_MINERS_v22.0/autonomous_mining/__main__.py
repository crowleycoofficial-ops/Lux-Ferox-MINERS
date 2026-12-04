import argparse,json,sys,time
from pathlib import Path
from .engine import Autonomous

def main():
 p=argparse.ArgumentParser(); p.add_argument('--store',required=True); s=p.add_subparsers(dest='cmd',required=True)
 for name in ('tick','run','benchmark'):
  a=s.add_parser(name); a.add_argument('--config',required=True); a.add_argument('--online',action='store_true'); a.add_argument('--ocr',action='store_true')
  if name!='tick': a.add_argument('--cycles',type=int,default=3 if name=='benchmark' else 0); a.add_argument('--interval',type=int,default=60)
 for name in ('stats','verify','dispatch','prospects','recovery','byproducts','feeds','cycles'): s.add_parser(name)
 x=p.parse_args(); e=Autonomous(x.store)
 try:
  if x.cmd in ('tick','run','benchmark'):
   c=json.loads(Path(x.config).read_text()); cycles=getattr(x,'cycles',1); interval=getattr(x,'interval',60)
   if cycles<0 or interval<1 or (x.cmd=='benchmark' and not 1<=cycles<=100): raise ValueError('invalid cycles')
   i=0; durations=[]; attempts=0; errors=0
   while cycles==0 or i<cycles:
    r=e.tick(c,x.online,x.ocr); i+=1; attempts+=r['network']['requests']; errors+=len(r['feed_errors'])+sum(z['state']=='error' for z in r['network']['results']); durations.append(r['elapsed_s']); durations=durations[-100:]
    print(json.dumps(r,ensure_ascii=False),flush=True)
    if cycles==0 or i<cycles: time.sleep(interval)
   if x.cmd=='benchmark': print(json.dumps({'cycles':i,'requests':attempts,'errors':errors,'elapsed_s':sum(durations),'mode':'online' if x.online else 'offline','counts':e.stats()}))
   return int(errors>0)
  elif x.cmd=='stats': r=e.stats()
  elif x.cmd=='verify': r={'errors':e.e.verify()}
  else:
   t={'dispatch':'auto_dispatch','prospects':'auto_prospects','recovery':'auto_recovery','byproducts':'auto_byproducts','feeds':'auto_feeds','cycles':'auto_cycles'}[x.cmd]
   r=[dict(z) for z in e.db.execute('SELECT * FROM '+t+' ORDER BY rowid DESC LIMIT 100')]
  print(json.dumps(r,ensure_ascii=False,indent=2)); return int(isinstance(r,dict) and bool(r.get('errors')))
 except KeyboardInterrupt: return 130
 finally: e.close()
if __name__=='__main__': sys.exit(main())
