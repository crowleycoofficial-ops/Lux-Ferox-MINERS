"""Local fixed three-lot demonstrator. Each scientific report is separately persisted."""
import json,tempfile
from pathlib import Path
from morphospatia.engine import P as P40
from morphostasis.engine import P as P41
from .engine import SpatialVeritasWorld,P as P42

def campaign(path):
    w=SpatialVeritasWorld(Path(path)/'campaign.sqlite3')
    head=w.init(10);receipts=[];reports={}
    for name,p in [('morphospatia',P40),('morphostasis',P41),('spatial_veritas',P42)]:
        f=getattr(w,'run_'+name)
        a=f('main',head,p);b=f('main',a['head'],p);head=a['head']
        receipts.append({'lot':name,'first':a,'repeat':b})
        reports[name]=w.inspect(a['report'])
    return {'receipts':receipts,'reports':reports,'integrity':w.verify_spatial_veritas()}

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        print(json.dumps(campaign(d),indent=2,allow_nan=False))
