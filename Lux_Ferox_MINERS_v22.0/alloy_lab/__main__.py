import argparse,json,sys
from .engine import run,verify

def main():
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('run','verify'):
        a=subs.add_parser(cmd)
        for k in ('refinery','furnace','concentrate'): a.add_argument(k)
        for k in ('furnace-declarations','refinery-declarations','declarations'): a.add_argument('--'+k)
        if cmd=='run': a.add_argument('--output',required=True); a.add_argument('--outbox')
        else: a.add_argument('snapshot')
    a=p.parse_args(); opts=(a.furnace_declarations,a.refinery_declarations,a.declarations)
    try:
        result=run(a.refinery,a.furnace,a.concentrate,a.output,*opts,a.outbox) if a.cmd=='run' else {'valid':verify(a.snapshot,a.refinery,a.furnace,a.concentrate,*opts)}
        print(json.dumps(result,ensure_ascii=False,indent=2)); return int(result.get('valid') is False)
    except Exception as e: print(str(e),file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
