"""Lot 157. Fixed offline availability scenarios; no orders or live vendors."""
from fractions import Fraction as F

# Per week planned receipts of standard 5 kg blanks, on a fixed 4-week horizon.
PLANS={'single':(100,0),'split':(60,40)}
# Availability of primary and secondary routes by week. Shared upstream failure is explicit.
SCENARIOS={'normal':((1,1),)*4,'primary_outage':((1,1),(0,1),(0,1),(1,1)),
           'shared_outage':((1,1),(0,0),(0,0),(1,1))}
DEMAND=100; INITIAL=50; UNIT_MASS=5; PRICES=(F(8),F(9))

def simulate(plan,scenario):
    allocation=PLANS[plan]; stock=INITIAL; backlog=0; rows=[]
    for t,avail in enumerate(SCENARIOS[scenario],1):
        received=tuple(a*b for a,b in zip(allocation,avail)); due=DEMAND+backlog
        opening=stock; opening_backlog=backlog
        filled=min(due,stock+sum(received)); stock+=sum(received)-filled;backlog=due-filled
        rows.append(dict(week=t,opening_stock=opening,opening_backlog=opening_backlog,received=list(received),issued=filled,closing_stock=stock,closing_backlog=backlog,receipt_cost_eur=str(sum(n*p for n,p in zip(received,PRICES)))))
    received=sum(sum(r['received']) for r in rows); issued=sum(r['issued'] for r in rows)
    assert INITIAL+received==issued+stock and 4*DEMAND==issued+backlog
    return dict(plan=plan,scenario=scenario,rows=rows,receipts=received,issued=issued,closing_stock=stock,closing_backlog=backlog,fill_fraction=str(F(issued,4*DEMAND)),receipt_cost_eur=str(sum(F(r['receipt_cost_eur']) for r in rows)),received_mass_kg=received*UNIT_MASS)

def run():
    return dict(schema='catena157.v1',assumptions=dict(initial_stock=INITIAL,weekly_demand=DEMAND,unit_mass_kg=UNIT_MASS,prices_eur=list(map(str,PRICES)),plans=PLANS,availability=SCENARIOS,scope='fixed fictional routes; no delayed catch-up receipts, actual sourcing or purchase'),rows=[simulate(p,s) for p in PLANS for s in SCENARIOS],physical_validation=False)
