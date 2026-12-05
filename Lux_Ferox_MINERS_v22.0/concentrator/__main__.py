import argparse,json,sys
from .engine import run,verify

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('run'); a.add_argument('--registry-store'); a.add_argument('--mining-store'); a.add_argument('--output',required=True)
    s.add_parser('verify').add_argument('snapshot'); x=p.parse_args()
    try:
        r=run(x.output,x.registry_store,x.mining_store) if x.cmd=='run' else {'valid':verify(x.snapshot)}
        print(json.dumps(r,ensure_ascii=False,indent=2)); return int(r.get('valid') is False)
    except Exception as e:
        print(str(e),file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
