import argparse,json,sys
from . import engine as e

def main():
    p=argparse.ArgumentParser(description='Technology stockpile; offline, unverified candidates'); p.add_argument('--db',required=True); sub=p.add_subparsers(dest='cmd',required=True)
    i=sub.add_parser('ingest'); [i.add_argument(k) for k in ('alloy','refinery','furnace','concentrate')]; [i.add_argument('--'+k) for k in ('fd','rd','ad')]
    q=sub.add_parser('search'); q.add_argument('snapshot'); [q.add_argument('--'+k) for k in ('kind','family','text','quantity','unit','conditions','minimum','maximum','direction','domain')]; q.add_argument('--limit',type=int,default=100)
    h=sub.add_parser('history'); h.add_argument('kind'); h.add_argument('logical_id'); s=sub.add_parser('snapshot'); s.add_argument('snapshot'); sub.add_parser('verify')
    args=p.parse_args(); d=vars(args); db=d.pop('db'); cmd=d.pop('cmd')
    try:
        if cmd=='ingest': out=e.ingest(db,d['alloy'],d['refinery'],d['furnace'],d['concentrate'],d['fd'],d['rd'],d['ad'])
        elif cmd=='search': out=e.search(db,d.pop('snapshot'),**d)
        elif cmd=='history': out=e.history(db,**d)
        elif cmd=='snapshot': out=e.get_snapshot(db,d['snapshot'])
        else:
            errors=e.verify(db); print(json.dumps({'errors':errors})); return int(bool(errors))
        print(json.dumps(out,ensure_ascii=False,indent=2)); return 0
    except (ValueError,OSError) as exc: print(str(exc),file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
