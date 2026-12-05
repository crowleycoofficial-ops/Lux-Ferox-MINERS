"""Lot 160: fixed eight-week civil insulation panel bookkeeping (offline)."""
from fractions import Fraction as F
from catena_industrialis.engine import PLANS,SCENARIOS,PRICES
from fabricabilitas.engine import batch
from fidelitas_industrialis.engine import CALENDARS,MAINTENANCE,WEEKS
from circularitas.engine import MODES,recover
INITIAL=F(250); DEMAND=80; PRICE=F(24); ELECTRICITY_PRICE=F(1,5)
# Non-energy conversion cost, fixed overhead and maintenance expenditure are separate.
CONVERSION=F(3); FIXED=F(250); SERVICE=F(100); IDLE_KWH=F(10); START_KWH=F(2)
SUPPLIES=('normal','primary_outage','shared_outage')

def simulate(supply,calendar,recovery):
 virgin=INITIAL; secondary=candidates=quarantine=residue=F(0); finished=backlog=0; rows=[]
 for i in range(WEEKS):
  # The four-week supplier scenario occurs once; weeks 5–8 are normal.
  avail=SCENARIOS[supply][i] if i<4 else (1,1)
  arrivals=tuple(a*b for a,b in zip(PLANS['split'],avail)); received=5*sum(arrivals)
  cost=sum(n*p for n,p in zip(arrivals,PRICES)); opening_mass=virgin+secondary+candidates+quarantine+residue+4*finished
  rec=recover(recovery,candidates);candidates=rec['remaining'];secondary+=rec['usable'];residue+=rec['residue'];virgin+=received
  # Complete 20-unit inspection blocks prevent changing the inherited offset distribution.
  starts=min(CALENDARS[calendar][i],20*int((virgin+secondary)//100)); required=5*starts
  used_secondary=min(secondary,required); used_virgin=required-used_secondary;secondary-=used_secondary;virgin-=used_virgin
  b=batch('series',starts);accepted=b['counts']['accepted'];quarantine+=b['quarantine_kg'];candidates+=F(b['recovery_candidate_kg']);residue+=F(b['residue_kg']);finished+=accepted
  sold=min(finished,DEMAND+backlog);finished-=sold;backlog+=DEMAND-sold
  electricity=IDLE_KWH+START_KWH*starts+rec['energy']; maintenance=SERVICE if i+1 in MAINTENANCE[calendar] else F(0)
  spending=cost+CONVERSION*starts+FIXED+maintenance+ELECTRICITY_PRICE*electricity
  closing_mass=virgin+secondary+candidates+quarantine+residue+4*finished
  if opening_mass+received != closing_mass+4*sold:raise ArithmeticError('mass balance')
  row=dict(week=i+1,received_kg=received,starts=starts,accepted=accepted,sold=sold,backlog=backlog,finished_units=finished,capacity=CALENDARS[calendar][i],opening_mass_kg=opening_mass,closing_mass_kg=closing_mass,virgin_stock_kg=virgin,secondary_stock_kg=secondary,candidate_stock_kg=candidates,quarantine_kg=quarantine,residue_kg=residue,virgin_used_kg=used_virgin,secondary_used_kg=used_secondary,secondary_produced_kg=rec['usable'],processed_kg=rec['processed'],electricity_kwh=electricity,receipt_cost_eur=cost,maintenance_eur=maintenance,spending_eur=spending,operating_cash_eur=PRICE*sold-spending)
  rows.append({k:str(v) if isinstance(v,F) else v for k,v in row.items()})
 total=lambda key:sum(F(r[key]) for r in rows)
 sold=int(total('sold')); electricity=total('electricity_kwh')
 return dict(supply=supply,calendar=calendar,recovery=recovery,rows=rows,starts=int(total('starts')),accepted=int(total('accepted')),sold=sold,backlog=backlog,finished_units=finished,received_kg=int(total('received_kg')),virgin_stock_kg=str(virgin),secondary_stock_kg=str(secondary),candidate_stock_kg=str(candidates),quarantine_kg=str(quarantine),residue_kg=str(residue),virgin_used_kg=str(total('virgin_used_kg')),secondary_used_kg=str(total('secondary_used_kg')),secondary_produced_kg=str(total('secondary_produced_kg')),electricity_kwh=str(electricity),energy_per_sold_kwh=str(electricity/sold) if sold else None,operating_cash_eur=str(total('operating_cash_eur')))

def run():
 return dict(schema='fluxus160.v1',assumptions=dict(weeks=WEEKS,initial_virgin_kg=str(INITIAL),demand_week=DEMAND,price_eur=str(PRICE),electricity_price_eur_kwh=str(ELECTRICITY_PRICE),nonenergy_conversion_eur_start=str(CONVERSION),fixed_eur_week=str(FIXED),maintenance_eur_event=str(SERVICE),idle_kwh_week=str(IDLE_KWH),kwh_start=str(START_KWH),scope='Fixed civil panel benchmark; mass conservation, electricity input ledger only (not thermodynamic energy balance), cash flows excluding opening inventory acquisition, taxes, financing and inventory valuation. No real process control.'),rows=[simulate(s,c,r) for s in SUPPLIES for c in CALENDARS for r in MODES],physical_validation=False)
