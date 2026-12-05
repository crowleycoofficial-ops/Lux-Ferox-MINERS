"""Static import graph and explicit benchmark reference graph; fixed v5.7 corpus."""
import ast, hashlib, json
from pathlib import Path
from nidus_ferox.engine import require, sha
from memoria_scientifica.engine import pointer, token
ROOT=Path(__file__).resolve().parents[1]
CORPUS=json.loads(Path(__file__).with_name('CORPUS_V57.json').read_text())
DOCS=tuple(sorted(x for x in CORPUS if x.endswith('/BENCHMARK_OFFLINE.json')))
MODULES=tuple(sorted(x.split('/')[0] for x in DOCS))

def raw(name):
    require(name in CORPUS,'outside frozen corpus')
    p=ROOT/name; require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),'invalid path')
    data=p.read_bytes();require(len(data)<=2_000_000 and hashlib.sha256(data).hexdigest()==CORPUS[name],'corpus integrity')
    return data

def load(name):return json.loads(raw(name))
def ref(name,path,value):return {'file':name,'file_sha256':CORPUS[name],'pointer':path,'value_sha256':sha(value)}
def resolve(r):
    name=r['file'];require(r['file_sha256']==CORPUS.get(name),'source hash mismatch')
    val=pointer(load(name),r['pointer']);require(sha(val)==r['value_sha256'],'value hash mismatch');return val

def walk(obj,path=''):
    yield path,obj
    if isinstance(obj,dict):
        for k,v in sorted(obj.items()):yield from walk(v,path+'/'+token(k))
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from walk(v,path+'/'+str(i))

def import_edges():
    edges={}
    for name in sorted(CORPUS):
        if not name.endswith('.py'):continue
        src=name.split('/')[0]
        for node in ast.walk(ast.parse(raw(name),filename=name)):
            if isinstance(node,ast.Import):targets=[a.name.split('.')[0] for a in node.names]
            elif isinstance(node,ast.ImportFrom) and node.level==0:targets=[(node.module or '').split('.')[0]]
            else:continue
            for dst in targets:
                if dst in MODULES and dst!=src:edges.setdefault((src,dst),set()).add((name,node.lineno))
    return [{'source':a,'target':b,'sites':[{'file':f,'line':l,'file_sha256':CORPUS[f]} for f,l in sorted(s)]} for (a,b),s in sorted(edges.items())]

def closure(nodes,edges):
    adj={n:set() for n in nodes}
    for a,b in edges:adj[a].add(b)
    reach={}
    for n in nodes:
        seen=set();todo=list(adj[n])
        while todo:
            v=todo.pop()
            if v not in seen:seen.add(v);todo.extend(adj[v]-seen)
        reach[n]=sorted(seen-{n})
    return reach

def run():
    imports=import_edges(); docs={n:load(n) for n in DOCS}; refs=[]; unresolved=[]
    for name,obj in docs.items():
        for path,v in walk(obj):
            if not isinstance(v,dict) or not {'file','file_sha256','pointer','value_sha256'}<=v.keys():continue
            target={k:v[k] for k in ('file','file_sha256','pointer','value_sha256')}
            site=ref(name,path,v)
            if target['file'] not in docs:
                unresolved.append({'site':site,'target':target,'reason':'OUTSIDE_BENCHMARK_CORPUS'});continue
            resolve(target);refs.append({'site':site,'target':target})
    reach=closure(MODULES,[(x['source'],x['target']) for x in imports]); incoming={n:sum(n in r for r in reach.values()) for n in MODULES}
    cycles=[];remaining=set(MODULES)
    while remaining:
        n=min(remaining);group=sorted({n}|{v for v in reach[n] if n in reach[v]});remaining.difference_update(group)
        if len(group)>1:cycles.append(group)
    return {'schema':'cartographia.report.v1','corpus_sha256':sha(CORPUS),'nodes':list(MODULES),'imports':imports,'references':refs,'unresolved':unresolved,'reachable':reach,'transitive_dependents':incoming,'cycles':cycles,'metrics':{'benchmarks':len(DOCS),'python_files':len(CORPUS)-len(DOCS),'import_edges':len(imports),'import_sites':sum(len(x['sites']) for x in imports),'explicit_reference_occurrences':len(refs),'distinct_reference_targets':len({(x['target']['file'],x['target']['pointer']) for x in refs}),'unresolved_references':len(unresolved),'cyclic_groups':len(cycles)},'physical_validation':False}
