"""Lot 159. Fixed annual schedules, synthetic unit economics for civil panels."""
from fractions import Fraction as F
from fabricabilitas.engine import batch
# Annual capacity in starts, fixed annual cost, variable cost per start.
LINES={'workshop':(4000,12000,F(16)), 'series':(16000,45000,F(12)), 'volume':(40000,130000,F(10))}
SCHEDULES={'small':(2000,1500),'medium':(10000,8000),'large':(30000,25000)}
SALE_PRICE=F(24)

def evaluate(line,schedule):
    capacity,fixed,variable=LINES[line]; planned,demand=SCHEDULES[schedule]; starts=min(capacity,planned)
    b=batch(line,starts); accepted=b['counts']['accepted']; sold=min(accepted,demand); total=fixed+variable*starts
    return dict(line=line,schedule=schedule,capacity=capacity,planned_starts=planned,starts=starts,accepted=accepted,sold=sold,unsold=accepted-sold,unserved_demand=demand-sold,demand=demand,utilization=str(F(starts,capacity)),annual_cost_eur=str(total),cost_per_accepted_eur=str(total/accepted) if accepted else None,cost_per_sold_eur=str(total/sold) if sold else None,sales_eur=str(SALE_PRICE*sold),operating_surplus_eur=str(SALE_PRICE*sold-total),manufacturing=b)

def run():
    rows=[evaluate(l,s) for l in LINES for s in SCHEDULES]
    return dict(schema='scalabilitas159.v1',assumptions=dict(lines={k:[a,b,str(c)] for k,(a,b,c) in LINES.items()},schedules=SCHEDULES,sale_price_eur=str(SALE_PRICE),scope='fixed fictional annual schedules; all started units charged; no inventory valuation, salvage income, depreciation, taxes, financing or real market demand'),rows=rows,physical_validation=False)
