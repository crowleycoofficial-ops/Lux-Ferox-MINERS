"""Lot 174: fixed synthetic system benchmark; no material qualification."""
from itertools import product
from fractions import Fraction as F
from interoperabilitas.engine import run as interfaces
from interdependentia.engine import run as dependencies
DEMANDS=(80,100,120)
def evaluate(i,d,demand):
 eligible=i['status']=='compatible' and d['service_available']
 flow=min(i['drive_capacity'],i['control_capacity']) if eligible else None
 # Unknown/incompatible/faulted configurations are not operated. Energy is modelled only for eligible configurations.
 qualified=eligible and flow>=demand
 return {'profile':i['profile'],'supply_w':i['supply_w'],'control_capacity':i['control_capacity'],'event':d['direct'],'demand':demand,'interface_status':i['status'],'dependency_service_available':d['service_available'],'eligible':eligible,'flow_m3_h':flow,'qualified':qualified,'power_w':i['drive_w']+20 if eligible else None,'specific_wh_m3':str(F(i['drive_w']+20,flow)) if eligible else None}
def run():
 rows=[evaluate(i,d,q) for i,d,q in product(interfaces()['rows'],dependencies()['rows'],DEMANDS)]
 return {'schema':'integratio174.v1','rows':rows,'counts':{'total':len(rows),'eligible':sum(r['eligible'] for r in rows),'qualified':sum(r['qualified'] for r in rows)},'physical_validation':False}
