"""Lot 173: deterministic monotone dependency closure, no failure probabilities."""
from itertools import product
GRAPH={'supply':(), 'control':('supply',), 'drive':('supply','control'), 'housing':(), 'service':('drive','housing')}
EVENTS=((),('supply',),('control',),('drive',),('housing',),('control','housing'))
def propagate(event):
 direct=set(event)
 if not direct<=GRAPH.keys():raise ValueError('unknown node')
 failed=set(direct)
 while True:
  new=failed|{n for n,deps in GRAPH.items() if failed.intersection(deps)}
  if new==failed:break
  failed=new
 return {'direct':sorted(direct),'indirect':sorted(failed-direct),'unavailable':sorted(failed),'service_available':'service' not in failed}
def run():return {'schema':'interdependentia173.v1','graph':GRAPH,'rows':[propagate(e) for e in EVENTS],'physical_validation':False}
