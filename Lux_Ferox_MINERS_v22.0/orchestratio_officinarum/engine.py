"""Nonpreemptive deterministic multi-workshop list scheduling."""
from assemblatio.engine import operations
STATIONS={'forming_station':('housing','forming'), 'precision_station':('housing','precision'), 'prep_bench':('components','preparation'), 'assembly_bench':('assembly','assembly'), 'metrology':('quality','dimensions'), 'testbench':('quality','flow'), 'transport':('logistics','transfer')}
def build(order,c,p,transfer=4):
    if type(transfer) is not int or transfer<=0: raise ValueError('invalid transfer')
    if not isinstance(order,str) or not order or ':' in order: raise ValueError('invalid order')
    ops=operations(c,p); out=[]
    for o in ops:
        station={'prepare':'prep_bench','assemble':'assembly_bench'}.get(o['id'],o['station'])
        deps={'assemble':['housing_transfer','parts_transfer'],'dimensional':['assembly_transfer']}.get(o['id'],o['deps'])
        out.append(dict(id=order+':'+o['id'],station=station,minutes=o['minutes'],deps=[order+':'+d for d in deps]))
    for name,parent in [('housing_transfer','housing'),('parts_transfer','prepare'),('assembly_transfer','assemble')]:
        out.append(dict(id=order+':'+name,station='transport',minutes=transfer,deps=[order+':'+parent]))
    return out

def schedule(ops,stations,skills):
    remaining={o['id']:o for o in ops}; done={}; busy={}
    if len(remaining)!=len(ops): raise ValueError('duplicate operation')
    for o in ops:
        if type(o['minutes']) is not int or o['minutes']<=0 or not set(o['deps'])<=remaining.keys() or o['station'] not in STATIONS: raise ValueError('invalid operation')
    # Detect cycles independently of equipment availability.
    todo=set(remaining)
    while todo:
        ready={i for i in todo if not (set(remaining[i]['deps'])&todo)}
        if not ready: raise ValueError('cyclic dependency')
        todo-=ready
    missing=sorted({o['station'] for o in ops if o['station'] not in stations or STATIONS[o['station']][1] not in skills})
    if missing: return {'status':'missing_capability','missing':missing,'timeline':[],'duration_min':None}
    while remaining:
        ready=[o for o in remaining.values() if set(o['deps'])<=done.keys()]
        def start(o): return max([busy.get(o['station'],0)]+[done[d]['end'] for d in o['deps']])
        o=min(ready,key=lambda o:(start(o),o['id'])); s=start(o); e=s+o['minutes']; done[o['id']]={**o,'start':s,'end':e,'workshop':STATIONS[o['station']][0]}; busy[o['station']]=e; del remaining[o['id']]
    return {'status':'scheduled','missing':[],'timeline':list(done.values()),'duration_min':max(busy.values(),default=0)}
