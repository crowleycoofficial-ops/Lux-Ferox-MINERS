import argparse,json
from pathlib import Path
from .engine import run,compare,InformatioWorld
from .demo import demo

def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='command',required=True)
    for name in ('run','compare'):
        a=s.add_parser(name); a.add_argument('request')
    a=s.add_parser('demo'); a.add_argument('directory'); a=s.add_parser('verify'); a.add_argument('database'); x=p.parse_args()
    if x.command in ('run','compare'):
        path=Path(x.request)
        if path.stat().st_size>65536: p.error('request too large')
        req=json.loads(path.read_text()); out=run(req) if x.command=='run' else compare(req)
    elif x.command=='demo':
        d=Path(x.directory); d.mkdir(parents=True,exist_ok=True)
        if (d/'information.sqlite3').exists(): p.error('fresh directory required')
        out=demo(d)
    else:
        if not Path(x.database).is_file(): p.error('database does not exist')
        out=InformatioWorld(x.database).verify_information()
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
