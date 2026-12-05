"""Lot 204: exhaustive three-period synthetic material and energy planning."""
from itertools import product
from scalabilitas_fabrilis.engine import series,ROUTES
from circulatio_materiae.engine import balance,nonnegative
from symbiosis_energetica.engine import heat_balance

ACTIONS=[(0,'standard',False,False)]+list(product(range(1,4),tuple(ROUTES),(False,True),(False,True)))

def step(pending,action,raw_cap,elec_cap,qualified,source_c):
    n,route,recover,reuse=action
    if action not in ACTIONS: raise ValueError('invalid action')
    nonnegative(pending,raw_cap,elec_cap,source_c)
    if type(qualified) is not bool: raise ValueError('invalid qualification')
    if recover and not qualified: return None
    batch=series(route,n)
    m=balance(pending,batch['raw_g'],batch['net_g'],recover,qualified)
    if recover and not m['feed_g']: return None # canonical no-op
    h=heat_balance(n*ROUTES[route]['energy_wh'],n*60,source_c,55,reuse)
    if reuse and not h['delivered_wh']: return None
    elec=batch['energy_wh']+m['recovery_wh']+h['aux_electricity_wh']
    if m['virgin_g']>raw_cap or elec>elec_cap: return None
    # Synthetic process/component costs from lot 199, raw priced at 2 cents/g.
    # Separate external heat and electrical prices in cents/Wh, rounded per period.
    cost=batch['cost_cents']-2*batch['raw_g']+2*m['virgin_g']+m['recovery_cost_cents']+(elec+4)//5+(h['external_heat_wh']+9)//10
    return dict(units=n,route=route,recover=recover,reuse=reuse,material=m,heat=h,electricity_wh=elec,cost_cents=cost)

def totals(rows):
    return dict(units=sum(r['units'] for r in rows),virgin_g=sum(r['material']['virgin_g'] for r in rows),net_g=sum(r['material']['net_g'] for r in rows),recovered_g=sum(r['material']['recovered_g'] for r in rows),reject_g=sum(r['material']['recovery_reject_g'] for r in rows),pending_end_g=rows[-1]['material']['pending_end_g'] if rows else 0,electricity_wh=sum(r['electricity_wh'] for r in rows),external_heat_wh=sum(r['heat']['external_heat_wh'] for r in rows),delivered_heat_wh=sum(r['heat']['delivered_wh'] for r in rows),cost_cents=sum(r['cost_cents'] for r in rows))

def score(t): return (-t['units'],t['virgin_g'],t['electricity_wh']+t['external_heat_wh'],t['cost_cents'])

def choose(raw_cap,elec_cap,qualified,source_c,allow_recovery=True,allow_heat=True):
    nonnegative(raw_cap,elec_cap,source_c)
    if any(type(x) is not bool for x in (qualified,allow_recovery,allow_heat)): raise ValueError('invalid flags')
    actions=[a for a in ACTIONS if (allow_recovery or not a[2]) and (allow_heat or not a[3])]
    best=None; best_score=None; count=0; transitions=0
    def visit(rows,pending):
        nonlocal best,best_score,count,transitions
        if len(rows)==3:
            count+=1; t=totals(rows); s=score(t)
            if best_score is None or s<best_score: best_score=s; best=dict(totals=t,periods=rows)
            return
        for a in actions:
            transitions+=1
            r=step(pending,a,raw_cap,elec_cap,qualified,source_c)
            if r is not None: visit(rows+[r],r['material']['pending_end_g'])
    visit([],0)
    return dict(raw_cap_g=raw_cap,electricity_cap_wh=elec_cap,qualified_recovery=qualified,source_c=source_c,allow_recovery=allow_recovery,allow_heat=allow_heat,complete_plans=count,transitions=transitions,winner=best,physical_execution=False)

def run(): return [choose(*c) for c in product((4500,6500),(250,450),(False,True),(40,80))]
