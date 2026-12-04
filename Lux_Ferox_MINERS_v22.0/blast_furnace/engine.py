"""Deterministic evidence-preserving fusion. Declarations are hypotheses, not proof."""
import collections, itertools, math, os, re, sqlite3, tempfile
from fractions import Fraction
from pathlib import Path
import registry
from concentrator import engine as conc
from concentrator.units import normalize

VERSION='furnace.v1'
MAX_BYTES=64*1024*1024
MAX_DECL=500
MAX_EDGES=5000
sha=conc.sha

def require(ok,msg):
    if not ok: raise ValueError(msg)

def read(path):
    p=Path(path)
    require(p.stat().st_size<=MAX_BYTES,'input size limit')
    return registry.load(p.read_bytes())

def exact_keys(obj,keys):
    require(isinstance(obj,dict) and set(obj)==set(keys.split()),'invalid declaration fields')

def label(s):
    require(isinstance(s,str) and 0<len(s.strip())<=500,'invalid label')
    return conc.clean(s)

def number(s):
    require(isinstance(s,str) and len(s)<=80 and re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',s),'invalid rational')
    try: return Fraction(s)
    except (ValueError,ZeroDivisionError): raise ValueError('invalid rational') from None

def snapshot(path):
    p=Path(path); data=read(p)
    require(p.stem==sha(data) and registry.canonical(data)==p.read_bytes() and data.get('schema')==conc.VERSION,'snapshot integrity')
    records=[]; ids=set(); positions=set()
    for group in data['groups']:
        for item in group['members']:
            r=item['record']; rid=item['record_id']
            registry.validate({'schema_version':'miner.batch.v1','miner':'science-miner','query':'validation','records':[r],'issues':[]})
            require(rid==sha(r) and rid not in ids and bool(item['links']),'record integrity')
            ids.add(rid); records.append(item)
            for link in item['links']:
                k=(link['batch_id'],link['position'])
                require(k not in positions and link['batch_id'] in data['input']['batch_ids'] and type(link['position']) is int and link['position']>=0 and link['miner'] in registry.SCHEMA['properties']['miner']['enum'],'link integrity')
                positions.add(k)
    require(len(records)<=conc.MAX_RECORDS and len(data['pending_tasks'])<=conc.MAX_TASKS,'snapshot bounds')
    records.sort(key=lambda i:i['record_id'])
    tasks=data['pending_tasks']; require(all(t['task_id']==sha(t['dispatch']) and t['state']=='AWAITING_MINER_BATCH' for t in tasks),'task integrity')
    rebuilt=conc.concentrate(records,tasks,data['metrics']['batch_bytes'],data['input']['batch_ids'])
    require(registry.canonical(rebuilt)==registry.canonical(data),'inconsistent concentration')
    return data

def equation(d):
    # Exact proportionality of affine equations over explicitly dimensionless variables.
    exact_keys(d,'record_id scope coefficients constant pointer')
    scope=label(d['scope']); label(d['pointer']); c=d['coefficients']
    require(isinstance(c,dict) and 0<len(c)<=20,'invalid coefficient map')
    terms={label(k):number(v) for k,v in c.items()}
    require(len(terms)==len(c),'duplicate normalized variable')
    terms={k:v for k,v in sorted(terms.items()) if v}
    require(bool(terms),'constant-only equation')
    pivot=next(iter(terms.values()))
    return [scope,[[k,str(v/pivot)] for k,v in terms.items()],str(number(d['constant'])/pivot)]

def port(d):
    exact_keys(d,'record_id direction quantity domain conditions unit minimum maximum pointer')
    require(d['direction'] in ('input','output'),'invalid direction')
    for k in ('quantity','domain','conditions','pointer'): label(d[k])
    require(d['conditions'].casefold().strip() not in ('unknown','inconnu','unspecified','n/a','-'),'unknown conditions')
    bounds=[]
    for k in ('minimum','maximum'):
        require(isinstance(d[k],str),'bounds must be decimal strings')
        n=normalize({'quantity':d['quantity'],'conditions':d['conditions'],'unit':d['unit'],'value':d[k]})
        require(n['state']=='NORMALIZED','unresolved port unit or bound'); bounds.append(n)
    a,b=bounds; require(Fraction(a['value'])<=Fraction(b['value']),'reversed bounds')
    return {'dimension':a['dimension'],'unit':a['unit'],'minimum':a['value'],'maximum':b['value']}

def fuse(data,declarations=None):
    dec=declarations if declarations is not None else {'schema':'furnace.declarations.v1','ports':[],'equations':[],'dependencies':[]}
    exact_keys(dec,'schema ports equations dependencies'); require(dec['schema']=='furnace.declarations.v1','declaration schema')
    require(all(isinstance(dec[k],list) and len(dec[k])<=MAX_DECL for k in ('ports','equations','dependencies')),'declaration bounds')
    records={i['record_id']:i for g in data['groups'] for i in g['members']}; byrecord={}; primitives=[]
    residues=[{'kind':'concentrator_residue','detail':r} for r in data['terril']]
    residues += [{'kind':'measurement_review','detail':r} for r in data['measurement_review']]
    for g in data['groups']:
        if g['route']!='candidate': continue
        members=g['members']; eligible=[i for i in members if i['record']['functions'] and i['record']['next_checks'] and i['record']['evidence_status']!='refuted']
        if not eligible:
            residues.append({'kind':'incomplete_primitive','detail':{'group_id':g['group_id'],'record_ids':[i['record_id'] for i in members]}}); continue
        ident=sha(['primitive.v1',g['group_id']]); ids=[i['record_id'] for i in eligible]
        for rid in ids: byrecord[rid]=ident
        primitives.append({'primitive_id':ident,'group_id':g['group_id'],'claim':g['normalized_claim'],'state':'CANDIDATE_UNVERIFIED','families':g['families'],'evidence':members,'eligible_record_ids':ids,'source_locator_count':len({i['record']['source']['locator'] for i in members}),'independence':'NOT_ESTABLISHED','measurements':[m for m in data['measurements'] if m['record_id'] in ids],'next_checks':sorted({x for i in eligible for x in i['record']['next_checks']}),'constraints':sorted({x for i in eligible for x in i['record']['constraints']})})
    ports=[]; equations=[]; edges=[]; seen=set()
    def attach(d,rid):
        require(rid in records,'unknown record reference')
        require(rid in byrecord,'ineligible record reference')
        return byrecord[rid]
    for kind,items in [('port',dec['ports']),('equation',dec['equations']),('dependency',dec['dependencies'])]:
        for d in items:
            did=sha([kind,d]); require(did not in seen,'duplicate declaration'); seen.add(did)
            # Never reroute quarantined records through invalid declarations.
            refs=[d.get('record_id')] if kind!='dependency' else [d.get('record_id'),d.get('requires_record_id')]
            require(all(isinstance(r,str) and r in records for r in refs),'unknown record reference')
            require(all(records[r]['record']['route']!='quarantine' for r in refs),'quarantine reference forbidden')
            try:
                a=attach(d,refs[0]);
                if kind=='port': ports.append({'id':did,'primitive':a,'declaration':d,'normalized':port(d)})
                elif kind=='equation': equations.append({'id':did,'primitive':a,'declaration':d,'signature':equation(d)})
                else:
                    exact_keys(d,'record_id requires_record_id relation pointer'); b=attach(d,refs[1]); label(d['pointer']); label(d['relation'])
                    edges.append({'id':did,'from':a,'to':b,'kind':'DECLARED_DEPENDENCY','declaration':d,'state':'REVIEW_ONLY'})
            except ValueError as e: residues.append({'kind':'unresolved_declaration','detail':{'id':did,'declaration':d,'reason':str(e)}})
    def add(edge):
        require(len(edges)<MAX_EDGES,'edge limit; partition input'); edges.append(edge)
    for a,b in itertools.combinations(ports,2):
        x,y=a['declaration'],b['declaration']; u,v=a['normalized'],b['normalized']
        if a['primitive']==b['primitive'] or x['direction']==y['direction']: continue
        if any(conc.clean(x[k])!=conc.clean(y[k]) for k in ('quantity','domain','conditions')): continue
        out,inp=(a,b) if x['direction']=='output' else (b,a)
        compatible=u['dimension']==v['dimension'] and u['unit']==v['unit'] and max(Fraction(u['minimum']),Fraction(v['minimum']))<=min(Fraction(u['maximum']),Fraction(v['maximum']))
        detail={'from':out['primitive'],'to':inp['primitive'],'ports':[out['id'],inp['id']],'kind':'INTERFACE_OVERLAP' if compatible else 'INTERFACE_MISMATCH','state':'REVIEW_ONLY'}
        if compatible: add(detail)
        else: residues.append({'kind':'interface_mismatch','detail':detail})
        require(len(residues)<=MAX_EDGES,'residue limit; partition input')
    for a,b in itertools.combinations(equations,2):
        if a['primitive']!=b['primitive'] and a['signature']==b['signature']:
            add({'from':a['primitive'],'to':b['primitive'],'equations':[a['id'],b['id']],'kind':'AFFINE_EQUIVALENCE','state':'DECLARATIONS_ONLY'})
    for x in data['lexical_review']:
        lookup={p['group_id']:p['primitive_id'] for p in primitives}; a,b=x['groups']
        if a in lookup and b in lookup: add({'from':lookup[a],'to':lookup[b],'kind':'LEXICAL_REVIEW','state':'REVIEW_ONLY'})
    # Shared families are indexed, not multiplied into quadratic implied links.
    families=collections.defaultdict(list)
    for p in primitives:
        for f in p['families']: families[f].append(p['primitive_id'])
    # Detect nodes participating in cycles by iterative reachability (bounded graph).
    adj=collections.defaultdict(set)
    for e in edges:
        if e['kind']=='DECLARED_DEPENDENCY': adj[e['from']].add(e['to'])
    cyclic=[]
    for start in sorted(adj):
        todo=list(adj[start]); visited=set()
        while todo:
            n=todo.pop()
            if n==start: cyclic.append(start); break
            if n not in visited: visited.add(n); todo.extend(adj.get(n,()))
    if cyclic: residues.append({'kind':'dependency_cycle','detail':{'primitive_ids':cyclic}})
    result={'schema':VERSION,'input_sha256':sha(data),'declarations_sha256':sha(dec),'primitives':primitives,'families':dict(sorted(families.items())),'ports':ports,'equations':equations,'edges':edges,'terril':residues,'isolation':data['isolation'],'pending_tasks':data['pending_tasks'],'metrics':{'primitives':len(primitives),'ports':len(ports),'equations':len(equations),'edges':dict(collections.Counter(e['kind'] for e in edges)),'residues':len(residues),'isolated':len(data['isolation']),'pending_tasks':len(data['pending_tasks']),'validated_primitives':0}}
    require(len(registry.canonical(result))<=MAX_BYTES,'output size limit')
    return result

def persist(output,result):
    output=Path(output); output.mkdir(parents=True,exist_ok=True); raw=registry.canonical(result); ident=registry.digest(raw); p=output/(ident+'.json')
    if p.exists(): require(p.read_bytes()==raw,'existing output integrity')
    else:
        fd,tmp=tempfile.mkstemp(dir=output)
        try:
            with os.fdopen(fd,'wb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    return p

def queue(path,result):
    # Persistent recovery outbox, not the lot-06 documentary auto_recovery schema.
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(path)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS furnace_outbox(id TEXT PRIMARY KEY, payload BLOB NOT NULL)')
        count=0
        with c:
            for kind,items in [('terril',result['terril']),('pending_miner',result['pending_tasks'])]:
                for item in items:
                    payload={'schema':'furnace.outbox.v1','kind':kind,'input_sha256':result['input_sha256'],'item':item,'state':'AWAITING_REVIEW'}; raw=registry.canonical(payload); ident=registry.digest(raw)
                    old=c.execute('SELECT payload FROM furnace_outbox WHERE id=?',(ident,)).fetchone()
                    if old: require(old[0]==raw,'outbox integrity')
                    else: count+=c.execute('INSERT INTO furnace_outbox VALUES(?,?)',(ident,raw)).rowcount
        return count
    finally: c.close()

def run(input_path,output,declarations=None,outbox=None):
    data=snapshot(input_path); result=fuse(data,read(declarations) if declarations else None); p=persist(output,result)
    return {'snapshot':str(p),'sha256':p.stem,'metrics':result['metrics'],'outbox_inserted':queue(outbox,result) if outbox else None}

def verify(path,input_path,declarations=None):
    p=Path(path); obj=read(p); expected=fuse(snapshot(input_path),read(declarations) if declarations else None)
    return p.stem==sha(obj) and p.read_bytes()==registry.canonical(expected)
