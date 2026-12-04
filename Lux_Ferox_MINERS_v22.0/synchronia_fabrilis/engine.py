"""Joint selection over two fixed civil ventilation orders and alternative routes."""
from itertools import product
from collections import Counter
from conceptio_generativa.engine import concept
from processus_fabrilis.engine import plans
from orchestratio_officinarum.engine import build,schedule,STATIONS
from logistica_materialis.engine import Ledger
ORDERS={'A':concept('A',2,'c24small','compact'),'B':concept('B',2,'c24small','wide')}
STOCKS={'ample':{'raw_g':4000,'fan_A':2,'fan_B':2,'controller_c24small':2},'tight':{'raw_g':2800,'fan_A':2,'fan_B':2,'controller_c24small':2},'controller_short':{'raw_g':4000,'fan_A':2,'fan_B':2,'controller_c24small':1}}
PROFILES={'equipped':set(STATIONS),'no_precision':set(STATIONS)-{'precision_station'},'no_test':set(STATIONS)-{'testbench'}}
SKILLS={s for _,s in STATIONS.values()}
def evaluate(choices,stock,stations,skills,deadline,energy_limit):
    needs=Counter(); ops=[]; energy=residue=flow=cost=0; selected={}
    for oid,p in zip(ORDERS,choices):
        if p is None: continue
        c=ORDERS[oid]; selected[oid]=p['route']; needs.update({'raw_g':p['gross_g'],'fan_'+c['fan']:c['count'],'controller_'+c['controller']:1}); ops+=build(oid,c,p)
        energy+=p['energy_wh']; residue+=p['residue_g']; flow+=c['flow_m3h']; cost+=p['process_cost_eur']
    timeline=schedule(ops,stations,skills); reasons=[]
    if any(v>stock.get(k,0) for k,v in needs.items()): reasons.append('stock')
    if energy>energy_limit: reasons.append('process_energy')
    if timeline['status']!='scheduled': reasons.append('capability')
    elif timeline['duration_min']>deadline: reasons.append('deadline')
    return {'selected':selected,'needs':dict(needs),'energy_wh':energy,'residue_g':residue,'nominal_flow_m3h':flow,'process_cost_eur':cost,'schedule':timeline,'reasons':reasons,'admissible':not reasons,'physical_execution':False}
def select(stock,stations,skills,deadline,energy_limit):
    if any(type(x) is not int or x<0 for x in (deadline,energy_limit)) or any(type(v) is not int or v<0 for v in stock.values()): raise ValueError('invalid limits')
    rows=[evaluate(x,stock,stations,skills,deadline,energy_limit) for x in product(*[[None]+plans(c) for c in ORDERS.values()])]
    key=lambda r:(-len(r['selected']),-r['nominal_flow_m3h'],r['energy_wh'],r['needs'].get('raw_g',0),r['process_cost_eur'],r['schedule']['duration_min'],tuple(sorted(r['selected'].items())))
    best=min((r for r in rows if r['admissible']),key=key)
    return {'winner':best,'candidates':rows,'status':('none','partial','all')[len(best['selected'])],'qualification':'not_performed'}
def run():
    return [{'stock':s,'profile':p,'deadline':d,'energy_limit':e,**select(STOCKS[s],PROFILES[p],SKILLS,d,e)} for s,p,d,e in product(STOCKS,PROFILES,(75,150),(100,200))]
def reserve_plan(ledger,rid,result):
    if not result['winner']['selected']: return 'no_plan'
    return ledger.reserve(rid,result['winner']['needs'])
