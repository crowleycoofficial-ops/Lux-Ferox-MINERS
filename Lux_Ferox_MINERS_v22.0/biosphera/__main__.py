import argparse,json
from pathlib import Path
from .engine import BioWorld,compare,simulate
from .demo import demo

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    for name in ('compare','simulate'):
        a=sub.add_parser(name); a.add_argument('request')
    a=sub.add_parser('demo'); a.add_argument('directory'); a=sub.add_parser('verify'); a.add_argument('database')
    x=p.parse_args()
    if x.command in ('compare','simulate'): out=(compare if x.command=='compare' else simulate)(json.loads(Path(x.request).read_text()))
    elif x.command=='demo':
        d=Path(x.directory); d.mkdir(parents=True,exist_ok=True)
        if (d/'bio.sqlite3').exists(): p.error('fresh directory required')
        out=demo(d)
    else:
        if not Path(x.database).is_file(): p.error('database does not exist')
        out=BioWorld(x.database).verify_bio()
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
