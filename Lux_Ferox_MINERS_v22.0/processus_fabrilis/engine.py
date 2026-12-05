"""Synthetic civil ventilation housing process routes; not shop instructions."""
from conceptio_generativa.engine import concept
# Yield numerator/denominator, duration factor, labor EUR, energy Wh per 500 g net, equipment
ROUTES={'standard':(4,5,12,25,30,'forming_station'),'efficient':(9,10,18,40,20,'precision_station')}
def plans(c):
    if c != concept(c['fan'],c['count'],c['controller'],c['housing']): raise ValueError('concept mismatch')
    if not c['compatible']: return []
    net=c['housing_material_g']; scale=net//500
    return [{'concept_id':c['id'],'route':r,'net_g':net,'gross_g':(net*d+n-1)//n,'residue_g':(net*d+n-1)//n-net,'fabrication_min':t*scale,'process_cost_eur':cost*scale,'energy_wh':e*scale,'equipment':eq,'recovery_credit_eur':0} for r,(n,d,t,cost,e,eq) in ROUTES.items()]
