import argparse,json
from pathlib import Path
from .engine import run,sym,ReticulumWorld
from .demo import demo

def main():
    a=argparse.ArgumentParser(description='RETICULUM offline civil educational heat network'); s=a.add_subparsers(dest='command',required=True)
    r=s.add_parser('run'); r.add_argument('request'); r.add_argument('--cache',required=True)
    d=s.add_parser('demo'); d.add_argument('directory')
    v=s.add_parser('verify'); v.add_argument('database')
    p=a.parse_args()
    if p.command=='run': result=run(json.loads(Path(p.request).read_text()),sym.organum.compute.Cache(p.cache))
    elif p.command=='demo': result=demo(p.directory)
    else:
        if not Path(p.database).is_file(): a.error('database does not exist')
        result=ReticulumWorld(p.database).verify_reticulum()
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__': main()
