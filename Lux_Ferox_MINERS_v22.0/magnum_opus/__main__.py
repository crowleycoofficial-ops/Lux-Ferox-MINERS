import argparse,json
from pathlib import Path
from .engine import demo,MagnumWorld,audit_manifest
from convergentia_finalis.engine import replay_all,ROOT
p=argparse.ArgumentParser(description='MINERS v22.0 — offline tools');s=p.add_subparsers(dest='command',required=True)
s.add_parser('audit');s.add_parser('replay');d=s.add_parser('demo');d.add_argument('database');d.add_argument('--structural-only',action='store_true');r=s.add_parser('resume');r.add_argument('database');r.add_argument('--branch',default='main');v=s.add_parser('verify');v.add_argument('database');v.add_argument('--structural-only',action='store_true');a=p.parse_args()
if a.command=='audit': result=audit_manifest(ROOT)
elif a.command=='replay':result={'benchmarks':len(replay_all()),'status':'PASS'}
elif a.command=='demo':result=demo(a.database,deep=not a.structural_only)
else:
 if not Path(a.database).is_file():p.error('existing database required')
 w=MagnumWorld(a.database)
 if a.command=='resume':result=w.run_convergentia208(a.branch,w.head(a.branch)[0])
 else:result=w.verify_convergentia208(verify_history=not a.structural_only)
print(json.dumps(result,indent=2,allow_nan=False));raise SystemExit(1 if result.get('status')=='FAIL' else 0)
