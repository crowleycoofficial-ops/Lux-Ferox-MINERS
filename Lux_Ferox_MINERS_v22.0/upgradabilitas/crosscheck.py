"""Independent due-date calendar check of fixed upgrade ledgers."""
from fractions import Fraction as F
from durabilitas.engine import REGIMES
from .engine import run

def verify():
    n=0
    for r in run()['rows']:
        bl,ml,rate=REGIMES[r['regime']]; due_b=1+bl;due_m=1+ml; generation='legacy'; last_m=1; purchase=600; energy=F(0); mass=10; hours=0; qhours=0; pv=F(600); price=F(r['price_eur_kwh'])
        can_upgrade=r['policy']!='legacy' and r['scenario'] not in ('unqualified','combined')
        for y in r['rows']:
            t=y['year']; early=can_upgrade and t==2 and r['policy'] in ('early_module','early_whole')
            whole=t==due_b or (early and r['policy']=='early_whole')
            change=whole or t==due_m or early
            event='replace' if whole else 'repair' if change else 'none'
            if change:
                generation='efficient' if can_upgrade else 'legacy';last_m=t;due_m=t+ml
                if whole:due_b=t+bl
            elapsed=t-last_m
            h=900 if whole else 950 if change else 1000
            i=F(1,5)+rate*elapsed if generation=='legacy' else F(7,50)+rate*elapsed/2
            expense=(600 if whole else 160)+(60 if generation=='efficient' else 0) if change else 0
            kg=10 if whole else 2 if change else 0
            ok1=not(t>=7 and r['scenario'] in ('combined','protocol_retired') and generation=='legacy')
            ok2=not(t>=7 and r['scenario'] in ('combined','efficiency_requirement') and i>F(9,50))
            q=h if ok1 and ok2 else 0
            delta=F(expense)/F(26,25)**(t-1)+h*i*price/F(26,25)**t
            assert (event,generation,h,q,expense,kg,h*i,delta)==(y['event'],y['module'],y['physical_service_h'],y['qualified_service_h'],y['purchase_eur'],y['added_kg'],F(y['energy_kwh']),F(y['present_cost_eur'])), (r['regime'],r['policy'],r['scenario'],t)
            purchase+=expense;energy+=h*i;mass+=kg;hours+=h;qhours+=q;pv+=delta;n+=1
        assert (purchase,energy,mass,hours,qhours,pv)==(F(r['purchase_eur']),F(r['energy_kwh']),r['purchased_kg'],r['physical_service_h'],r['qualified_service_h'],F(r['discounted_cost_eur']))
    return {'passed':n,'scope':'Independent due dates and event accounting, shared synthetic assumptions.'}
