import argparse,json
from pathlib import Path
from .engine import EcoWorld,compare
from .demo import demo
p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
a=sub.add_parser('compare'); a.add_argument('request'); a=sub.add_parser('demo'); a.add_argument('directory'); a=sub.add_parser('verify'); a.add_argument('database')
x=p.parse_args()
if x.command=='compare': out=compare(json.loads(Path(x.request).read_text()))
elif x.command=='demo':
    d=Path(x.directory); d.mkdir(parents=True,exist_ok=True)
    if (d/'eco.sqlite3').exists(): p.error('fresh directory required')
    out=demo(d)
else:
    if not Path(x.database).is_file(): p.error('database does not exist')
    out=EcoWorld(x.database).verify_eco()
print(json.dumps(out,ensure_ascii=False,indent=2))
