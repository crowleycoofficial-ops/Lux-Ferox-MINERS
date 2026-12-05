"""Independent fixed calendar formula for the lifecycle ledger."""
from fractions import Fraction as F
from durabilitas.engine import REGIMES
from .engine import run

def verify():
 count=0
 for row in run()['rows']:
  b,m,rate=REGIMES[row['regime']];policy=row['policy'];price=F(row['price_eur_kwh'])
  for y in row['rows']:
   t=y['year']-1
   if policy=='run_to_failure':
    body=module=t;event='none';service=1000 if t<min(b,m) else 0
   elif policy=='modular':
    body=t%b;module=body%m
    event='replace' if t and body==0 else 'repair' if body and module==0 else 'none'
    service=1000-{'replace':100,'repair':50,'none':0}[event]
   else:
    body=module=t%min(b,m);event='replace' if t and body==0 else 'none';service=1000-(100 if event=='replace' else 0)
   energy=service*(F(1,5)+rate*module);cost={'replace':600,'repair':160,'none':0}[event]
   pv=F(cost)*F(25,26)**t+energy*price*F(25,26)**(t+1)
   assert (event,body,module,service,energy,pv)==(y['event'],y['body_age'],y['module_age'],y['service_h'],F(y['energy_kwh']),F(y['present_cost_eur'])),y
   count+=1
 return {'schema':'vita165.crosscheck.v1','passed':count,'method':'Closed-form calendar ages, event schedule, service, electricity and discounted costs versus sequential simulation. Same declared parameters; not independent physical validation.'}
