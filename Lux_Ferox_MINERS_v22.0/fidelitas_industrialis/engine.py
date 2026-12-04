"""Lot 161: prescribed civil panel line capacity calendars, not a failure predictor."""
from fractions import Fraction as F
WEEKS=8
CAPACITY=100
CALENDARS={
 'nominal':(100,)*8,
 'reactive':(100,100,0,0,100,100,100,100),
 'planned':(100,80,100,100,80,100,100,100),
 'planned_residual_fault':(100,80,0,0,80,100,100,100),
}
MAINTENANCE={ 'nominal':(), 'reactive':(3,4), 'planned':(2,5), 'planned_residual_fault':(2,3,4,5)}

def calendar(name):
 c=CALENDARS[name]
 return dict(name=name,capacity=list(c),maintenance_weeks=list(MAINTENANCE[name]),available_starts=sum(c),capacity_fraction=str(F(sum(c),CAPACITY*WEEKS)),lost_capacity=CAPACITY*WEEKS-sum(c))

def run():
 return dict(schema='fidelitas161.v1',rows=[calendar(k) for k in CALENDARS],scope='Prescribed alternative capacity calendars; maintenance effects assumed, not estimated. No MTBF, lifetime or actual reliability inferred.')
