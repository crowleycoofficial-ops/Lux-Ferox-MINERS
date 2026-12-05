"""Evidence-preserving refinement, bounded exact arithmetic; no automatic scientific certification."""
import collections, itertools, re, sqlite3
from fractions import Fraction
from pathlib import Path
import registry
from blast_furnace import engine as f
from concentrator.units import normalize

VERSION='refinery.v1'
# Seven SI dimensions ordered kg, m, s, A, K, mol, cd.
DIMS={'1':(0,0,0,0,0,0,0),'kg':(1,0,0,0,0,0,0),'m':(0,1,0,0,0,0,0),'s':(0,0,1,0,0,0,0),'A':(0,0,0,1,0,0,0),'K':(0,0,0,0,1,0,0),'mol':(0,0,0,0,0,1,0),'cd':(0,0,0,0,0,0,1),'N':(1,1,-2,0,0,0,0),'Pa':(1,-1,-2,0,0,0,0),'J':(1,2,-2,0,0,0,0),'W':(1,2,-3,0,0,0,0),'Hz':(0,0,-1,0,0,0,0),'V':(1,2,-3,-1,0,0,0),'m/s':(0,1,-1,0,0,0,0),'kg/m³':(1,-3,0,0,0,0,0)}
PROFILES={
 'architected_material':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method'),
 'mechanical_metamaterial':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method','load_regime','orientation'),
 'acoustic_metamaterial':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method','frequency_band','losses'),
 'photonic_metamaterial':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method','frequency_band','losses'),
 'thermal_metamaterial':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method','temperature_range','losses'),
 'biomimetic':('biological_reference','biological_function','mechanism','engineering_mapping','scale_limit','test_method','baseline'),
 'hierarchical_material':('composition','geometry','feature_scale','mechanism','boundary_conditions','fabrication','test_method','scale_hierarchy'),
 'adaptive_material':('composition','geometry','mechanism','stimulus','response','cycle_life','test_method','boundary_conditions'),
 'circular_material':('composition','process','feedstock_variability','contaminants','recovery_route','test_method','baseline')}
ROUTING={'architected_material':['material-miner','process-miner','math-miner'],'mechanical_metamaterial':['material-miner','math-miner','process-miner'],'acoustic_metamaterial':['material-miner','math-miner','science-miner'],'photonic_metamaterial':['material-miner','science-miner','math-miner'],'thermal_metamaterial':['material-miner','energy-miner','math-miner'],'biomimetic':['bio-miner','material-miner','robotics-miner','failure-miner'],'hierarchical_material':['material-miner','bio-miner','process-miner'],'adaptive_material':['material-miner','tech-miner','failure-miner'],'circular_material':['material-miner','process-miner','resource-miner','failure-miner']}
EMPTY={'schema':'refinery.declarations.v1','profiles':[],'models':[],'intervals':[],'lineages':[]}

def check(ok,msg): f.require(ok,msg)
def label(s): return f.label(s)
def rational(s): return f.number(s)
def dimension(v):
    check(isinstance(v,list) and len(v)==7 and all(type(x) is int and abs(x)<=12 for x in v),'invalid SI dimension'); return tuple(v)
def monomial_model(d):
    f.exact_keys(d,'record_id pointer scope variables terms'); label(d['scope']); label(d['pointer'])
    variables=d['variables']; check(isinstance(variables,dict) and 0<len(variables)<=20,'variable limit')
    dims={k:dimension(v) for k,v in variables.items()}; check(all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,31}',k) for k in dims),'invalid symbol')
    check(isinstance(d['terms'],list) and 1<=len(d['terms'])<=50,'term limit')
    collected=collections.defaultdict(Fraction); term_dims={}
    for t in d['terms']:
        f.exact_keys(t,'coefficient coefficient_dimension powers'); c=rational(t['coefficient']); cd=dimension(t['coefficient_dimension']); powers=t['powers']
        check(isinstance(powers,dict) and set(powers)<=set(dims) and all(type(p) is int and 0<=p<=8 for p in powers.values()),'only bounded polynomial powers')
        key=(tuple(sorted((k,p) for k,p in powers.items() if p)),cd)
        if c:
            collected[key]+=c; term_dims[key]=tuple(cd[i]+sum(dims[k][i]*p for k,p in key[0]) for i in range(7))
    # Check every nonzero declared term before cancellation.
    check(len(set(term_dims.values()))<=1,'DIMENSION_MISMATCH')
    terms=sorted((k,c) for k,c in collected.items() if c); check(bool(terms),'ZERO_POLYNOMIAL')
    pivot=terms[0][1]; sig=[d['scope'],{k:list(v) for k,v in sorted(dims.items())},[[list(map(list,k[0])),list(k[1]),str(c/pivot)] for k,c in terms]]
    return {'state':'HOMOGENEOUS_DECLARATION_ONLY','signature':sig,'dimension':list(next(iter(term_dims.values())))}

def interval(d):
    f.exact_keys(d,'record_id pointer quantity conditions unit minimum maximum'); label(d['pointer']); label(d['conditions']); label(d['quantity']); check(d['conditions'].casefold().strip() not in ('unknown','inconnu','unspecified','n/a','-'),'unknown conditions')
    a,b=[normalize({'quantity':d['quantity'],'conditions':d['conditions'],'unit':d['unit'],'value':d[k]}) for k in ('minimum','maximum')]
    check(a['state']==b['state']=='NORMALIZED','UNRESOLVED_INTERVAL'); lo,hi=rational(a['value']),rational(b['value']); check(lo<=hi,'REVERSED_INTERVAL')
    return {'minimum':str(lo),'maximum':str(hi),'unit':a['unit'],'dimension':a['dimension'],'state':'DECLARED_BOUNDS_NOT_CONFIDENCE_INTERVAL'}

def refine(data,dec=None):
    dec=EMPTY if dec is None else dec
    f.exact_keys(dec,'schema profiles models intervals lineages'); check(dec['schema']=='refinery.declarations.v1','declaration schema')
    check(all(isinstance(dec[k],list) and len(dec[k])<=500 for k in ('profiles','models','intervals','lineages')),'declaration limit')
    byrecord={r['record_id']:p['primitive_id'] for p in data['primitives'] for r in p['evidence'] if r['record_id'] in p['eligible_record_ids']}
    records={r['record_id']:r['record'] for p in data['primitives'] for r in p['evidence'] if r['record_id'] in byrecord}
    outputs={p['primitive_id']:{'primitive':p,'state':'UNVERIFIED_REFINED_CANDIDATE','maturity':{'level':'T0','note':'candidate identified; no demonstrated model or test'},'profiles':[],'models':[],'intervals':[],'evidence_review':{'independence':'NOT_ESTABLISHED','declared_lineages':[],'missing_lineage_record_ids':list(p['eligible_record_ids'])},'checks':list(p['next_checks'])} for p in data['primitives']}
    residual=[{'kind':'inherited','detail':r} for r in data['terril']]; seen=set(); lineage={}
    for kind in ('profiles','models','intervals','lineages'):
        for d in dec[kind]:
            check(isinstance(d,dict),'invalid declaration'); rid=d.get('record_id'); check(isinstance(rid,str) and rid in byrecord,'unknown or ineligible record reference'); ident=f.sha([kind,d]); check(ident not in seen,'duplicate declaration'); seen.add(ident); out=outputs[byrecord[rid]]
            try:
                if kind=='profiles':
                    f.exact_keys(d,'record_id pointer profile attributes'); label(d['pointer']); profile=d['profile']; check(profile in PROFILES,'unknown profile'); attrs=d['attributes']; check(isinstance(attrs,dict) and set(attrs)<=set(PROFILES[profile]),'unknown profile attributes');
                    for v in attrs.values(): label(v)
                    missing=[x for x in PROFILES[profile] if x not in attrs or attrs[x].strip().casefold() in ('unknown','inconnu','unspecified','n/a','-')]; item={'id':ident,'declaration':d,'missing':missing,'state':'INCOMPLETE' if missing else 'DECLARED_COMPLETE_UNVERIFIED','miners':ROUTING[profile]}; out['profiles'].append(item)
                    if missing: residual.append({'kind':'profile_gap','detail':item})
                elif kind=='models': out['models'].append({'id':ident,'declaration':d,**monomial_model(d)})
                elif kind=='intervals': out['intervals'].append({'id':ident,'declaration':d,**interval(d)})
                else:
                    f.exact_keys(d,'record_id pointer lineage_id'); label(d['pointer']); label(d['lineage_id']); check(rid not in lineage,'duplicate lineage for record'); lineage[rid]=d['lineage_id']; out['evidence_review']['declared_lineages'].append(d); out['evidence_review']['missing_lineage_record_ids'].remove(rid)
            except (ValueError,TypeError) as e: residual.append({'kind':'unresolved_'+kind,'detail':{'id':ident,'declaration':d,'reason':str(e)}})
    models=[(pid,m) for pid,o in outputs.items() for m in o['models']]; relations=[]
    for (a,x),(b,y) in itertools.combinations(models,2):
        if a!=b and x['signature']==y['signature']:
            check(len(relations)<f.MAX_EDGES,'relation limit; partition input'); relations.append({'from':a,'to':b,'models':[x['id'],y['id']],'kind':'POLYNOMIAL_PROPORTIONALITY','state':'DECLARATIONS_ONLY'})
    result={'schema':VERSION,'input_sha256':f.sha(data),'declarations_sha256':f.sha(dec),'primitives':list(outputs.values()),'relations':relations,'inherited_edges':data['edges'],'inherited_ports':data['ports'],'inherited_equations':data['equations'],'terril':residual,'isolation':data['isolation'],'pending_tasks':data['pending_tasks'],'metrics':{'primitives':len(outputs),'profiles':sum(len(o['profiles']) for o in outputs.values()),'homogeneous_models':len(models),'relations':len(relations),'intervals':sum(len(o['intervals']) for o in outputs.values()),'residues':len(residual),'scientifically_validated':0}}
    check(len(registry.canonical(result))<=f.MAX_BYTES,'output size limit'); return result

def run(furnace_path,concentrate_path,output,furnace_declarations=None,declarations=None,outbox=None):
    check(f.verify(furnace_path,concentrate_path,furnace_declarations),'furnace integrity/replay failure')
    r=refine(f.read(furnace_path),f.read(declarations) if declarations else None); p=f.persist(output,r)
    return {'snapshot':str(p),'sha256':p.stem,'metrics':r['metrics'],'outbox_inserted':queue(outbox,r) if outbox else None}

def verify(path,furnace_path,concentrate_path,furnace_declarations=None,declarations=None):
    if not f.verify(furnace_path,concentrate_path,furnace_declarations): return False
    p=Path(path); r=refine(f.read(furnace_path),f.read(declarations) if declarations else None); return p.stem==f.sha(r) and p.read_bytes()==registry.canonical(r)


def queue(path,result):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); db=sqlite3.connect(path)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS refinery_outbox(id TEXT PRIMARY KEY, payload BLOB NOT NULL)'); count=0
        with db:
            for kind,items in [('terril',result['terril']),('pending_miner',result['pending_tasks'])]:
                for item in items:
                    raw=registry.canonical({'schema':'refinery.outbox.v1','kind':kind,'input_sha256':result['input_sha256'],'item':item,'state':'AWAITING_REVIEW'}); ident=registry.digest(raw)
                    old=db.execute('SELECT payload FROM refinery_outbox WHERE id=?',(ident,)).fetchone()
                    if old: check(old[0]==raw,'outbox integrity')
                    else: count+=db.execute('INSERT INTO refinery_outbox VALUES(?,?)',(ident,raw)).rowcount
        return count
    finally: db.close()
