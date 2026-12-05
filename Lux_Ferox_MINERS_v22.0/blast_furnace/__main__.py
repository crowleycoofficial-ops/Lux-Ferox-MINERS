import argparse,json,sys
from .engine import run,verify
from concentrator.engine import run as concentrate

def main():
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest='cmd',required=True)
    a=subs.add_parser('run'); a.add_argument('input'); a.add_argument('--output',required=True); a.add_argument('--outbox'); a.add_argument('--declarations')
    a=subs.add_parser('pipeline'); a.add_argument('--registry-store'); a.add_argument('--mining-store'); a.add_argument('--concentrates',required=True); a.add_argument('--output',required=True); a.add_argument('--outbox'); a.add_argument('--declarations')
    a=subs.add_parser('verify'); a.add_argument('snapshot'); a.add_argument('input'); a.add_argument('--declarations')
    args=p.parse_args()
    try:
        if args.cmd=='verify': result={'valid':verify(args.snapshot,args.input,args.declarations)}
        else:
            source=args.input if args.cmd=='run' else concentrate(args.concentrates,args.registry_store,args.mining_store)['snapshot']
            result=run(source,args.output,args.declarations,args.outbox)
        print(json.dumps(result,ensure_ascii=False,indent=2)); return int(result.get('valid') is False)
    except Exception as e: print(str(e),file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
