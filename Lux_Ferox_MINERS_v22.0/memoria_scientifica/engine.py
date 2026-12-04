"""Frozen v5.4 corpus; index explicit residues, never infer scientific validity."""
import hashlib,json,re
from pathlib import Path
from nidus_ferox.engine import require,sha
ROOT=Path(__file__).resolve().parents[1]
CORPUS=json.loads(Path(__file__).with_name('CORPUS_V54.json').read_text())

def token(x):return str(x).replace('~','~0').replace('/','~1')
def pointer(obj,path):
    require(isinstance(path,str) and (path=='' or path.startswith('/')),'invalid pointer')
    for key in path.split('/')[1:]:
        key=key.replace('~1','/').replace('~0','~')
        if isinstance(obj,list):
            require(re.fullmatch(r'0|[1-9][0-9]*',key) is not None,'invalid array index');obj=obj[int(key)]
        else:obj=obj[key]
    return obj

def load(name):
    require(name in CORPUS,'not in frozen corpus')
    p=ROOT/name; require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),'invalid corpus path')
    require(p.stat().st_size<=2_000_000,'benchmark too large')
    raw=p.read_bytes();require(hashlib.sha256(raw).hexdigest()==CORPUS[name],'benchmark hash mismatch')
    return json.loads(raw)

def reference(name,path,value):
    return {'file':name,'file_sha256':CORPUS[name],'pointer':path,'value_sha256':sha(value)}

def resolve(ref):
    name=ref['file'];require(ref['file_sha256']==CORPUS.get(name),'source hash mismatch')
    v=pointer(load(name),ref['pointer']);require(sha(v)==ref['value_sha256'],'value hash mismatch');return v

def residues(obj,path=''):
    if isinstance(obj,dict):
        for k,v in sorted(obj.items()):
            here=path+'/'+token(k)
            if k=='residues' and isinstance(v,list):
                for i,item in enumerate(v):yield here+'/'+str(i),item
            else:yield from residues(v,here)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from residues(v,path+'/'+str(i))

def run():
    docs=[];entries=[]
    for name in sorted(CORPUS):
        obj=load(name);module=name.split('/')[0]
        docs.append({'module':module,'source':reference(name,'',obj),'declared_schema':obj.get('schema'),'status':'ARCHIVED_BENCHMARK_NOT_PHYSICAL_EVIDENCE'})
        for path,item in residues(obj):
            kind=item.get('kind',item.get('type','UNCLASSIFIED')) if isinstance(item,dict) else 'UNCLASSIFIED'
            if not isinstance(kind,str):kind='UNCLASSIFIED'
            entries.append({'module':module,'kind':kind,'source':reference(name,path,item),'content_sha256':sha(item)})
    return {'schema':'memoria_scientifica.index.v1','documents':docs,'residue_occurrences':entries,'metrics':{'documents':len(docs),'residue_occurrences':len(entries),'distinct_residue_contents':len({x['content_sha256'] for x in entries})},'physical_validation':False}

def query(index,module=None,kind=None):
    require(module is None or module in {x['module'] for x in index['documents']},'unknown module')
    require(kind is None or isinstance(kind,str) and len(kind)<=128,'invalid kind')
    return [x for x in index['residue_occurrences'] if (module is None or x['module']==module) and (kind is None or x['kind']==kind)]
