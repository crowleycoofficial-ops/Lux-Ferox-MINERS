"""Deterministic resource-constrained list scheduling (not globally optimal)."""
def operations(c,p):
    return [dict(id='housing',minutes=p['fabrication_min'],station=p['equipment'],deps=[]),dict(id='prepare',minutes=5*c['count'],station='bench',deps=[]),dict(id='assemble',minutes=8*c['count'],station='bench',deps=['housing','prepare']),dict(id='dimensional',minutes=5,station='metrology',deps=['assemble']),dict(id='functional',minutes=10,station='testbench',deps=['dimensional'])]
def schedule(ops,stations):
    remaining={o['id']:o for o in ops}; done={}; busy={}
    if len(remaining)!=len(ops): raise ValueError('duplicate operation')
    for o in ops:
        if type(o['minutes']) is not int or o['minutes']<=0 or not set(o['deps'])<=remaining.keys(): raise ValueError('invalid operation')
    missing=sorted({o['station'] for o in ops}-set(stations))
    if missing: return {'status':'missing_equipment','missing':missing,'timeline':[],'duration_min':None}
    while remaining:
        ready=[o for o in remaining.values() if set(o['deps'])<=done.keys()]
        if not ready: raise ValueError('cyclic dependency')
        def start(o): return max([busy.get(o['station'],0)]+[done[d]['end'] for d in o['deps']])
        o=min(ready,key=lambda o:(start(o),o['id'])); s=start(o); end=s+o['minutes']; done[o['id']]={**o,'start':s,'end':end}; busy[o['station']]=end; del remaining[o['id']]
    return {'status':'scheduled','missing':[],'timeline':list(done.values()),'duration_min':max((o['end'] for o in done.values()),default=0)}
