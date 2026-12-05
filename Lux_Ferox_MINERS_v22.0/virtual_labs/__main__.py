import argparse,json,sys,sqlite3
from .engine import run

def main():
    p=argparse.ArgumentParser(description='Offline virtual laboratory experiment manager')
    for k in ('db','snapshot','request','forge','outbox','workshop','output','ledger'): p.add_argument('--'+k,required=True)
    a=p.parse_args()
    try: print(json.dumps(run(a.db,a.snapshot,a.request,a.forge,a.outbox,a.workshop,a.output,a.ledger),indent=2)); return 0
    except (ValueError,OSError,sqlite3.Error) as exc: print(str(exc),file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
