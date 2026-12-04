import argparse,json,sys
from . import engine as e

def main():
    p=argparse.ArgumentParser(description='Civil panel concept design, offline'); p.add_argument('--db',required=True); p.add_argument('--snapshot',required=True); p.add_argument('--request',required=True)
    sub=p.add_subparsers(dest='command',required=True); r=sub.add_parser('run'); r.add_argument('--output',required=True); r.add_argument('--outbox'); v=sub.add_parser('verify'); v.add_argument('file')
    a=p.parse_args()
    try:
        if a.command=='run': print(json.dumps(e.run(a.db,a.snapshot,a.request,a.output,a.outbox),indent=2)); return 0
        valid=e.verify(a.file,a.db,a.snapshot,a.request); print(json.dumps({'verified':valid})); return int(not valid)
    except (ValueError,OSError) as exc: print(str(exc),file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
