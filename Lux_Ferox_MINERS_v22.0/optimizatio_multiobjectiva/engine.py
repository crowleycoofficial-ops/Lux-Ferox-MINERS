"""Exact finite Pareto comparison; no scalar weights or qualification claims."""
def objectives(c,demand):
    if type(demand) is not int or demand<=0: raise ValueError('invalid demand')
    if not c['compatible']: raise ValueError('incompatible concept')
    return (-min(c['flow_m3h'],demand),c['power_w'],c['mass_g'],c['cost_eur'],c['replacement_mass_g'])
def dominates(a,b):
    if len(a)!=len(b): raise ValueError('objective dimensions differ')
    return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))
def pareto(concepts,demand):
    if type(demand) is not int or demand<=0: raise ValueError('invalid demand')
    rows=[(c,objectives(c,demand)) for c in concepts]
    return [c for c,a in rows if not any(dominates(b,a) for _,b in rows)]
