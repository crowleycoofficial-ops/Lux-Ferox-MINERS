"""Lot 158. Synthetic dimensional inspection and exact material accounting."""
from fractions import Fraction as F
# Signed measured deviations in tenths of a mm, repeated in fixed blocks of 20.
OFFSETS={'workshop':(0,4,-3,8,-8,10,-10,0,3,-4,6,-6,9,-9,12,-14,16,-18,20,-22),
         'series':(0,2,-2,4,-4,6,-6,8,-8,10,-10,1,-1,3,-3,5,-5,7,12,-12),
         'volume':(0,2,-2,4,-4,6,-6,8,-8,10,-10,1,-1,3,-3,5,-5,7,-7,12)}
TOL=10; UNCERTAINTY=2; BLANK_MASS=5; PANEL_MASS=4

def inspect(deviation):
    # Worst-case interval decision, not a calibrated measurement instrument.
    if abs(deviation)+UNCERTAINTY<=TOL:return 'accepted'
    if abs(deviation)-UNCERTAINTY>TOL:return 'rejected'
    return 'indeterminate'

def batch(process,starts=100):
    if type(starts) is not int or starts<0:raise ValueError('invalid starts')
    counts={k:0 for k in ('accepted','rejected','indeterminate')}
    for i in range(starts):counts[inspect(OFFSETS[process][i%20])]+=1
    # Indeterminate units are quarantined. No salvage credit for them.
    incoming=starts*BLANK_MASS; good=counts['accepted']*PANEL_MASS; hold=counts['indeterminate']*PANEL_MASS
    cut=starts*(BLANK_MASS-PANEL_MASS); rejected=counts['rejected']*PANEL_MASS
    recovered=F(3,4)*cut+F(1,2)*rejected; residual=cut+rejected-recovered
    assert incoming==good+hold+recovered+residual
    return dict(process=process,starts=starts,counts=counts,accepted_fraction=str(F(counts['accepted'],starts)) if starts else None,input_kg=incoming,good_kg=good,quarantine_kg=hold,recovery_candidate_kg=str(recovered),residue_kg=str(residual),mass_yield=str(F(good,incoming)) if incoming else None)

def run():
    return dict(schema='fabricabilitas158.v1',assumptions=dict(nominal_thickness_mm=50,tolerance_tenths_mm=TOL,uncertainty_tenths_mm=UNCERTAINTY,offsets=OFFSETS,blank_kg=BLANK_MASS,panel_kg=PANEL_MASS,cut_recovery_fraction='3/4',rejected_recovery_fraction='1/2',scope='synthetic measurements; recovery candidates only, no demonstrated recycling or product certification'),rows=[batch(p) for p in OFFSETS],physical_validation=False)
