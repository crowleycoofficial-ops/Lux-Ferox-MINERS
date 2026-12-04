import argparse,json,sys,sqlite3
from .engine import consume

def main():
    p=argparse.ArgumentParser(description='Offline civil-panel workshop consumer'); p.add_argument('--db',required=True); p.add_argument('--snapshot',required=True); p.add_argument('--request',required=True); p.add_argument('--forge',required=True); p.add_argument('--outbox',required=True); p.add_argument('--output',required=True); p.add_argument('--ledger',required=True); p.add_argument('--cells',type=int,default=8); a=p.parse_args()
    try: print(json.dumps(consume(a.db,a.snapshot,a.request,a.forge,a.outbox,a.output,a.ledger,a.cells),indent=2)); return 0
    except (ValueError,OSError,sqlite3.Error) as exc: print(str(exc),file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
