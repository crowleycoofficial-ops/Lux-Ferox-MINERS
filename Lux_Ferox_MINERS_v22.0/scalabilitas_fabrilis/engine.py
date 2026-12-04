"""Lot 199: synthetic series economics, integer cents and grams."""
from processus_fabrilis.engine import plans
from synchronia_fabrilis.engine import ORDERS
from conceptio_generativa.engine import FANS, CONTROLLERS
CONCEPT=ORDERS['B']
ROUTES={p['route']:p for p in plans(CONCEPT)}
SETUP={'standard':(20,3000,10),'efficient':(30,5000,15)} # min, cents, Wh

def count(n):
    if type(n) is not int or n<0: raise ValueError('invalid count')
    return n

def series(route,n):
    count(n); p=ROUTES[route]; t,c,e=SETUP[route]
    parts=100*(CONCEPT['count']*FANS[CONCEPT['fan']][3]+CONTROLLERS[CONCEPT['controller']][5])
    unit=parts+100*p['process_cost_eur']+2*p['gross_g']
    return dict(route=route,units=n,net_g=n*p['net_g'],raw_g=n*p['gross_g'],residue_g=n*p['residue_g'],energy_wh=n*p['energy_wh']+(e if n else 0),cost_cents=n*unit+(c if n else 0),station_min=n*p['fabrication_min']+(t if n else 0),setup_min=t if n else 0)

def run(): return [series(r,n) for r in ROUTES for n in (0,1,2,4,8,16,32)]
