"""Separate partition-preserving graph identity from coarse observation signatures."""
from heterodoxia.engine import evaluate,features
from agon_scientificus.engine import predictions

def key(c):return (c['n'],tuple(map(tuple,c['edges'])))

def cross_signature(c):
    n=c['n'];h=n//2
    degrees=[sum(i in e and e[0]//h!=e[1]//h for e in c['edges']) for i in range(n)]
    return (n,*sorted((tuple(sorted(degrees[:h])),tuple(sorted(degrees[h:])))))

def signature(c):return tuple('?' if v is None else str(int(v)) for v in predictions(c).values())+(str(int(c['commutes'])),)

def extension(source,prior):
    known={key(c) for c in source['cases']};out={}
    for r in prior['perturbatio']['rows']:
        k=(r['n'],tuple(map(tuple,r['after_edges'])))
        if k not in known and k not in out:
            n,e=k;c=evaluate({'id':f'new:{n}:{len(out):03d}','n':n,'edges':e,'features':features(n,e)})
            if c['commutes']!=r['after'] or c['refutes']!=r['after_refutes']:raise ValueError('historical mismatch')
            out[k]={**c,'origin':{'source':r['source'],'kind':r['kind']}}
    return list(out.values())

def run(source,prior):
    old=source['cases'];new=extension(source,prior);seen_struct={key(c) for c in old};seen_cross={cross_signature(c) for c in old};seen_obs={signature(c) for c in old};rows=[]
    for c in new:
        k=key(c);s=cross_signature(c);o=signature(c)
        rows.append({'id':c['id'],'origin':c['origin'],'new_structure':k not in seen_struct,'new_cross_signature':s not in seen_cross,'new_prediction_signature':o not in seen_obs,'cross_signature':[s[0],list(s[1]),list(s[2])],'prediction_signature':list(o)})
        seen_struct.add(k);seen_cross.add(s);seen_obs.add(o)
    return {'schema':'novitas.fixed.v1','historical':{'structures':len(old),'cross_signatures':len({cross_signature(c) for c in old}),'prediction_signatures':len({signature(c) for c in old})},'extended':{'structures':len(seen_struct),'cross_signatures':len(seen_cross),'prediction_signatures':len(seen_obs)},'rows':rows,'new_cases':new,'scope':'signature equality is weaker than graph equivalence; no claim of semantic novelty outside this fixed corpus'}
