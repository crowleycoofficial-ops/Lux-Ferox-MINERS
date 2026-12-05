"""Lot 162: fixed hypothetical material recovery in a civil panel mass balance."""
from fractions import Fraction as F
MODES=('storage','qualified_hypothesis','failed_qualification')
CAP_KG=F(50)
YIELD=F(4,5)
ENERGY_PER_KG=F(1,2)

def recover(mode,opening):
 if mode not in MODES or opening<0:raise ValueError('invalid recovery input')
 # Unqualified material remains in TERRIL. Only the explicit hypothetical qualified route processes it.
 processed=min(opening,CAP_KG) if mode=='qualified_hypothesis' else F(0)
 usable=processed*YIELD
 return dict(processed=processed,usable=usable,residue=processed-usable,energy=processed*ENERGY_PER_KG,remaining=opening-processed)

def run(rows):
 return dict(schema='circularitas162.v1',assumptions=dict(capacity_kg=str(CAP_KG),mass_yield=str(YIELD),electricity_kwh_per_kg=str(ENERGY_PER_KG),qualification='hypothetical; no actual material validation; no credit for unqualified material'),comparisons=[{k:r[k] for k in ('supply','calendar','recovery','starts','sold','virgin_used_kg','secondary_used_kg','secondary_produced_kg','candidate_stock_kg','residue_kg','electricity_kwh','energy_per_sold_kwh','operating_cash_eur')} for r in rows])
