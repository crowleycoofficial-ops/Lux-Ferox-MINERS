"""Seeded bounded evolutionary search, with immutable lineage and recovery receipts."""
from pathlib import Path
import math,sqlite3,platform
from contextlib import closing
import numpy as np, scipy, skimage
import registry
from blast_furnace import engine as f
from virtual_labs import engine as upstream
from .geometry import FAMILIES,geometry,metrics,mesh,obj
VERSION='morphogenesis.v1'

def pareto(rows):
    def dominates(a,b): return all(x<=y for x,y in zip(a['objectives'],b['objectives'])) and any(x<y for x,y in zip(a['objectives'],b['objectives']))
    return [a for a in rows if not any(dominates(b,a) for b in rows)]

def search(seed=42,n=24,population=10,generations=4,target=.65):
    if type(seed) is not int or not 0<=seed<2**32 or type(population) is not int or not 5<=population<=24 or type(generations) is not int or not 1<=generations<=10 or type(n) is not int or not 16<=n<=48 or not .2<=target<=.85: raise ValueError('invalid bounded experiment')
    rng=np.random.default_rng(seed); rows=[]; active=[]; history=[]
    def new(family): return {'family':family,'frequency':int(rng.integers(1,4)),'seed':int(rng.integers(0,2**32)),'hierarchy':float(rng.choice([0,.1,.2])),'solid_fraction':float(np.clip(1-target+rng.uniform(-.15,.15),.1,.8))}
    for gen in range(generations):
        batch=[]
        for slot in range(population):
            parents=[]
            if gen==0 or slot<2: g=new(FAMILIES[slot%len(FAMILIES)] if gen==0 else str(rng.choice(FAMILIES)))
            else:
                p=active[int(rng.integers(len(active)))]; q=active[int(rng.integers(len(active)))]; parents=[p['id'],q['id']]; g=dict(p['genome']); g['hierarchy']=q['genome']['hierarchy']; g['solid_fraction']=float(np.clip((g['solid_fraction']+q['genome']['solid_fraction'])/2+rng.normal(0,.035),.1,.8)); g['frequency']=int(np.clip(g['frequency']+rng.integers(-1,2),1,4)); g['seed']=int(rng.integers(0,2**32))
            a=geometry(g,n); m=metrics(a); rec={'generation':gen,'slot':slot,'parents':parents,'genome':g,'metrics':m,'geometry_sha256':registry.digest(a.tobytes()),'objectives':[abs(m['porosity']-target),1-m['solid_largest_fraction'],1-m['void_largest_fraction']], 'physical_validation':False}; rec['id']=f.sha(rec); rows.append(rec); batch.append(rec)
        front=pareto(active+batch); active=sorted(front,key=lambda a:(sum(a['objectives']),a['id']))[:population]; history.append({'generation':gen,'front_size':len(front),'best_sum':min(sum(a['objectives']) for a in active)})
    final=pareto(rows); selected=sorted(final,key=lambda a:(sum(a['objectives']),a['id']))[0]; return {'seed':seed,'grid':n,'population':population,'generations':generations,'target_porosity':target,'candidates':rows,'front_ids':[a['id'] for a in final],'selected_id':selected['id'],'history':history,'scope':'geometry-only multiobjective search; not material performance'}

def run(snapshot,output,ledger,**kwargs):
    snapshot=Path(snapshot); data=f.read(snapshot); f.require(snapshot.stem==f.sha(data) and snapshot.read_bytes()==registry.canonical(data) and data.get('schema')==upstream.VERSION,'upstream integrity')
    output=Path(output); output.mkdir(parents=True,exist_ok=True); result=search(**kwargs); selected=next(a for a in result['candidates'] if a['id']==result['selected_id']); mask=geometry(selected['genome'],result['grid']); m=mesh(mask); mp=f.persist(output,{'schema':'morphogenesis.mesh.v1',**m}); raw=obj(m).encode(); op=output/(registry.digest(raw)+'.obj'); f.require(not op.exists() or op.read_bytes()==raw,'OBJ integrity failure'); op.write_bytes(raw) if not op.exists() else None
    keep=set(result['front_ids']); residues=[{'kind':'dominated_geometry','candidate':a,'reason':'dominated for current geometric objectives only'} for a in result['candidates'] if a['id'] not in keep]; residues.append({'kind':'physical_properties_not_computed','candidate_id':selected['id'],'next':['mesh convergence','dimensional scale','homogenization','fabricability','physical validation']})
    if not m['edge_manifold_closed']: residues.append({'kind':'mesh_edge_check_failed','candidate_id':selected['id'],'next':['repair topology','repeat edge incidence check','compare repaired geometry to original']})
    report={'schema':VERSION,'source_virtual_snapshot':snapshot.stem,'source_scope':'integrity checked; independent synthetic geometry experiment','environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'scikit_image':skimage.__version__},'search':result,'mesh_sha256':mp.stem,'obj_sha256':registry.digest(raw),'mesh_closed_edge_check':m['edge_manifold_closed'],'terril':residues,'physical_validations':0}; rp=f.persist(output,report); inserted=0
    with closing(sqlite3.connect(ledger)) as c:
        c.execute('CREATE TABLE IF NOT EXISTS morphology_ledger(id TEXT PRIMARY KEY,kind TEXT,payload BLOB)')
        with c:
            for kind,items in [('candidate',result['candidates']),('terril',residues)]:
                for item in items:
                    raw=registry.canonical({'schema':'morphogenesis.receipt.v1','report':rp.stem,'kind':kind,'item':item}); key=registry.digest(raw); old=c.execute('SELECT kind,payload FROM morphology_ledger WHERE id=?',(key,)).fetchone()
                    if old: f.require(old==(kind,raw),'ledger integrity failure')
                    else: inserted+=c.execute('INSERT INTO morphology_ledger VALUES(?,?,?)',(key,kind,raw)).rowcount
    return {'snapshot':str(rp),'mesh':str(mp),'obj':str(op),'inserted':inserted,'sha256':rp.stem}


def regrade(report_path,target):
    """Re-evaluate all retained and rejected geometries for a different porosity target."""
    p=Path(report_path); r=f.read(p); f.require(p.stem==f.sha(r) and p.read_bytes()==registry.canonical(r) and r.get('schema')==VERSION,'report integrity'); f.require(isinstance(target,(int,float)) and not isinstance(target,bool) and .2<=target<=.85,'target range')
    rows=[]
    for a in r['search']['candidates']:
        mask=geometry(a['genome'],r['search']['grid']); f.require(registry.digest(mask.tobytes())==a['geometry_sha256'],'geometry replay mismatch'); m=metrics(mask); rows.append({'id':a['id'],'objectives':[abs(m['porosity']-target),1-m['solid_largest_fraction'],1-m['void_largest_fraction']]})
    return {'schema':'morphogenesis.regrade.v1','source_report':p.stem,'target_porosity':target,'front_ids':[a['id'] for a in pareto(rows)],'evaluated':len(rows),'physical_validations':0}
