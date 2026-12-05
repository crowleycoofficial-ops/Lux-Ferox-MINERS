"""Typed, curated provenance graph for the fixed thermal mathematics only."""
from nidus_ferox.engine import sha
import json
from pathlib import Path

def historical():
    return json.loads((Path(__file__).resolve().parents[1]/"examples/lot99/REPORT.json").read_text())["report"]

DERIVATION={"premises":["TH-02","EIG"],"argument":"On each connected component let w=v-mean(v). L1=0. If Lw=lambda*w exactly, then A^8 v=mean(v)1+(1-lambda/8)^8 w by linearity and induction. A constant component is the zero mode. The premise is tested in rational arithmetic.","status":"DERIVATION_TEXT"}

def run(prior=None):
    p=historical() if prior is None else prior
    t=p['theoremata']; e=p['experimentum']; r=p['recuperatio']
    nodes=[];edges=[]
    def node(id,kind,status,source,statement):
        nodes.append({'id':id,'kind':kind,'status':status,'source_sha256':sha(source),'statement':statement})
    def edge(a,b,k):edges.append({'from':a,'to':b,'relation':k})
    for l in t['lemmas']:node(l['id'],'lemma',l['status'],l,l['statement'])
    for i in t['identities']:node('ID-'+str(i['m']),'identity','COEFFICIENT_VERIFIED' if i['verified'] else 'FAILED',i,'Composition identity at m='+str(i['m']))
    for h in e['hypotheses']:
        node(h['id'],'hypothesis',h['status'],h,h['statement'])
        for j,w in enumerate(h.get('witnesses',[])):
            rows=[x for x in e['cases'] if [x['geometry'],x['profile']]==w]
            if len(rows)!=1:raise ValueError('missing witness')
            id=h['id']+'-W'+str(j+1);node(id,'counterexample','REPLAYED',rows[0],'/'.join(w));edge(id,h['id'],'REFUTES')
    node('REC','recovery','REPLAYED',r,'Historical thermal residue recovery')
    node('EIG','identity','DERIVATION_TEXT',DERIVATION,'If Lw=lambda*w then (I-L/8)^8 w=(1-lambda/8)^8 w; induction on powers, independent of spectrum fitting')
    node('D-102','deduction','CONDITIONAL',DERIVATION,'Component mean plus a single exact centered eigenmode admits an exact scalar formula')
    for a,b in [('TH-01','TH-02'),('TH-01','TH-03'),('ID-2','TH-03'),('ID-4','TH-03'),('TH-02','D-102'),('EIG','D-102')]:edge(a,b,'PREMISE_FOR')
    edge('REC','H1','CONTEXT_FOR');edge('REC','H2','CONTEXT_FOR')
    validate(nodes,edges)
    return {'schema':'nexus.fixed.v1','nodes':nodes,'edges':edges,'derivation':DERIVATION,'prior_sections_sha256':{k:sha(p[k]) for k in ('theoremata','experimentum','recuperatio')},'scope':'curated links, not automatic entailment; independence not established','physical_validation':False}
def validate(nodes,edges):
    ids={x['id'] for x in nodes}
    if len(ids)!=len(nodes):raise ValueError('duplicate node')
    pairs=set();incoming={i:set() for i in ids}
    for e in edges:
        a,b,k=e['from'],e['to'],e['relation']
        if a not in ids or b not in ids or a==b or (a,b,k) in pairs or k not in ('PREMISE_FOR','REFUTES','CONTEXT_FOR'):raise ValueError('bad edge')
        pairs.add((a,b,k));incoming[b].add(a)
    done=set()
    while len(done)<len(ids):
        ready={i for i in ids-done if incoming[i]<=done}
        if not ready:raise ValueError('cycle')
        done|=ready
    return True
