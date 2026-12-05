import argparse,json,sys
from .engine import run,verify

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
    for name in ('run','verify'):
        a=s.add_parser(name); a.add_argument('furnace'); a.add_argument('concentrate'); a.add_argument('--furnace-declarations'); a.add_argument('--declarations')
        if name=='run': a.add_argument('--output',required=True); a.add_argument('--outbox')
        else: a.add_argument('snapshot')
    a=p.parse_args()
    try:
        r=run(a.furnace,a.concentrate,a.output,a.furnace_declarations,a.declarations,a.outbox) if a.cmd=='run' else {'valid':verify(a.snapshot,a.furnace,a.concentrate,a.furnace_declarations,a.declarations)}
        print(json.dumps(r,ensure_ascii=False,indent=2)); return int(r.get('valid') is False)
    except Exception as e: print(str(e),file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
