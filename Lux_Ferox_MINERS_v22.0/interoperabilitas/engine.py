"""Lot 172: synthetic civil ventilation interface contracts."""
from itertools import product
PROFILES={
 'nominal':('air','v1',24,60,100,100),
 'high_flow':('air','v1',24,90,100,160),
 'wrong_function':('heat','v1',24,60,100,100),
 'wrong_protocol':('air','v2',24,60,100,100),
 'wrong_voltage':('air','v1',48,60,100,100),
 'oversize':('air','v1',24,60,120,100),
 'unknown_protocol':('air',None,24,60,100,100),
}
SUPPLIES=(80,120)
CONTROLS=(80,120)
def assess(profile,supply,control):
 f,p,v,w,d,q=PROFILES[profile]
 checks={'functional':f=='air','informational':None if p is None else p=='v1','energy':v==24 and w<=supply,'dimensional':d<=100,'aggregate_energy':w+20<=supply}
 status='incompatible' if False in checks.values() else 'unknown' if None in checks.values() else 'compatible'
 return {'profile':profile,'supply_w':supply,'control_capacity':control,'checks':checks,'status':status,'drive_w':w,'drive_capacity':q}
def run():return {'schema':'interoperabilitas172.v1','rows':[assess(*x) for x in product(PROFILES,SUPPLIES,CONTROLS)],'physical_validation':False}
