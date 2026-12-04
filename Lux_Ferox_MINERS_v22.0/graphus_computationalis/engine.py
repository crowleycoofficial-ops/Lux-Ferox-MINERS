"""Fixed educational decay DAGs, no external expression inputs or code generation."""
from fractions import Fraction as F
from memoria_persistens.engine import METHODS,H,CHECKPOINTS
from memoria_computationalis.engine import factor
from isomorphia.engine import DOMAINS
from nidus_ferox.engine import sha,require

HORIZONS=CHECKPOINTS[1:]
REQUESTS=tuple((m,n,d) for m in METHODS for n in HORIZONS for d in DOMAINS)
MODES=('direct','shared')

def build(mode):
    require(mode in MODES,'unknown fixed graph mode')
    nodes=[]; outputs=[]; common={}
    def add(op,args=(),value=None,context=None):
        item={'op':op,'args':list(args),'value':value,'context':context}
        key=sha(item)
        if mode=='shared' and key in common:return common[key]
        i=len(nodes);nodes.append(item);common[key]=i;return i
    for m,n,d in REQUESTS:
        scale,ts,unit=DOMAINS[d]
        x=add('const',value='1',context='normalized_initial')
        f=add('const',value=str(factor(m,H)),context=m+':'+str(H))
        for k in range(1,n+1):
            x=add('mul',(x,f),context=f'{m}:step:{k}')
        s=add('const',value=str(scale),context=d+':scale')
        y=add('mul',(x,s),context=d+':output:'+m+':'+str(n))
        outputs.append({'domain':d,'method':m,'n':n,'unit':unit,'time_s':str(n*H*ts),'node':y})
    return {'schema':'graphus.decay.fixed.v1','mode':mode,'nodes':nodes,'outputs':outputs}

def metrics(g):
    nodes=g['nodes']; depth=[]; edges=0
    for i,node in enumerate(nodes):
        args=node['args']; require(all(type(j) is int and 0<=j<i for j in args),'non-topological dependency')
        require((node['op']=='const' and len(args)==0) or (node['op']=='mul' and len(args)==2),'invalid operation')
        depth.append(0 if not args else 1+max(depth[j] for j in args));edges+=len(args)
    return {'nodes':len(nodes),'edges':edges,'multiplications':sum(n['op']=='mul' for n in nodes),'depth':max(depth),'outputs':len(g['outputs']),'graph_sha256':sha(g)}

def run():
    return {'schema':'graphus.report.v1','graphs':{m:metrics(build(m)) for m in MODES}}
