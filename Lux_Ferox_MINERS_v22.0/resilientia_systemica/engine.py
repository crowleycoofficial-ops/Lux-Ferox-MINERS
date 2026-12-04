"""Lot 177: capacity redundancy, common supply failure and restoration."""
from itertools import product
ARCH={'single':(100,), 'parallel':(60,60), 'redundant':(100,100)}
EVENTS=('none','drive_0','supply'); DEMANDS=(60,100,120)
def evaluate(arch,event,demand):
    caps=ARCH[arch]; flows=[]
    # 12 one-hour intervals; fault begins at t=3, restored at t=8.
    for t in range(12):
        active=3<=t<8
        q=0 if active and event=='supply' else sum(c for i,c in enumerate(caps) if not(active and event=='drive_0' and i==0))
        flows.append(q)
    return {'architecture':arch,'event':event,'demand':demand,'capacity':flows,'qualified_hours':sum(q>=demand for q in flows),'degraded_hours':sum(0<q<demand for q in flows),'outage_hours':flows.count(0),'unmet_volume_m3':sum(max(0,demand-q) for q in flows),'restored_at_h':8 if event!='none' and sum(caps)>=demand and min(flows)<demand else None}
def run(): return {'schema':'resilientia177.v1','rows':[evaluate(*x) for x in product(ARCH,EVENTS,DEMANDS)],'physical_validation':False,'probabilistic':False}
