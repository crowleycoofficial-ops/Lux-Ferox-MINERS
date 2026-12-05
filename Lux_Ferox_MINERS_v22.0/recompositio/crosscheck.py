"""Independent explicit expected intervention table for the fixed cases."""
from fractions import Fraction as F
from .engine import run
# kg retired, intervention cost, lost service, collateral function count
TABLE={
 'integral':[(0,0,0,0),(10,600,100,2),(10,600,100,2),(10,600,100,2),(10,660,100,2),(10,660,100,2),(10,660,100,1)],
 'cartridge':[(0,0,0,0),(2,160,50,1),(2,160,50,1),(8,440,100,0),(2,220,50,1),(2,220,50,1),(2,220,50,0)],
 'split':[(0,0,0,0),(1.5,120,35,0),(.5,60,25,0),(8,440,100,0),(.5,90,25,0),(1.5,150,35,0),(2,240,60,0)]}
ORDER=('no_change','air_failure','control_failure','housing_failure','protocol','efficiency','both_upgrades')
def verify():
    checked=0
    for r in run()['rows']:
        i=ORDER.index(r['event']); mass,cost,lost,collateral=TABLE[r['architecture']][i]
        blocked=r['qualification']=='unverified' and i>=4
        if blocked: mass,cost,lost,collateral=0,0,0,0
        hours=1000-lost; energy=hours*(F(7,50) if not blocked and i in (5,6) else F(1,5))
        expected=(F(str(mass)),cost,lost,collateral,hours,0 if blocked else hours,energy,cost+energy*F(r['price_eur_kwh']))
        actual=(F(r['retired_kg']),r['intervention_eur'],r['downtime_h'],len(r['collateral_functions']),r['physical_service_h'],r['qualified_service_h'],F(r['energy_kwh']),F(r['incremental_year_cost_eur']))
        assert expected==actual,(r,expected,actual)
        checked+=1
    return {'rows_checked':checked,'scalar_checks':checked*8,'passed':True,'method':'Independent fixed table and direct equations; not physical validation.'}
