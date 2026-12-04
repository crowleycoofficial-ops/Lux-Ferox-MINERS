"""Offline concentration of validated miner records and documentary dispatch tasks.
No claim promotion, network, LLM invocation or execution of source content.
"""
import collections, itertools, json, os, re, sqlite3, tempfile, unicodedata
from pathlib import Path
import registry
from .units import normalize

VERSION='concentrate.v1'
MAX_RECORDS=1000
MAX_TASKS=1000
MAX_BYTES=16*1024*1024
FAMILIES={
 'conversion':r'convert|conversion|transform.*énergie|energy conversion',
 'storage':r'storage|stockage|accumul|battery|batterie',
 'transmission':r'transmission|transfert|transfer|propagat',
 'transformation':r'fabricat|manufactur|transform|usinage|mould|moulage|recycl',
 'perception':r'sensor|capteur|detect|détect|measurement|mesure|perception',
 'regulation':r'control|contrôle|regulat|régulat|stabili|feedback|rétroaction',
 'computation':r'calcul|comput|algorithm|algorith|optimis|optimiz',
 'assembly':r'assembl|joining|bonding|liaison',
 'repair':r'repair|répar|maintenance|regener|régénér',
 'adaptation':r'adapt|learning|apprent|reconfig',
 'replication':r'replicat|réplicat|reproduc|reproduct|copie',
}

def sha(x): return registry.digest(registry.canonical(x))
def clean(x): return ' '.join(unicodedata.normalize('NFC',x).split())
def open_ro(path):
    c=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True); c.row_factory=sqlite3.Row; c.execute('BEGIN'); return c

def limited(rows,limit,label):
    data=rows.fetchmany(limit+1)
    if len(data)>limit: raise ValueError(f'{label}: limit exceeded; use a smaller source store')
    return data

def read_records(store):
    if store is None: return [],0,[]
    c=open_ro(Path(store)/'registry.sqlite3')
    try:
        size=c.execute('SELECT COALESCE(SUM(length(payload)),0) FROM records').fetchone()[0]+c.execute('SELECT COALESCE(SUM(length(raw)),0) FROM batches').fetchone()[0]
        if size>MAX_BYTES: raise ValueError('registry input bytes exceeded')
        rows=limited(c.execute('SELECT id,route,payload FROM records ORDER BY id'),MAX_RECORDS,'records')
        batch_rows=limited(c.execute('SELECT id,raw FROM batches ORDER BY id'),MAX_RECORDS,'batches')
        size=sum(len(r['raw']) for r in batch_rows)+sum(len(r['payload']) for r in rows)
        if size>MAX_BYTES: raise ValueError('registry input bytes exceeded')
        records={}; batches=[]; links=collections.defaultdict(list)
        for b in batch_rows:
            if registry.digest(b['raw'])!=b['id']: raise ValueError('batch integrity')
            data=registry.validate(registry.load(b['raw'])); batches.append(b['id'])
            expect=[(i,sha(r)) for i,r in enumerate(data['records'])]
            actual=[tuple(r) for r in c.execute('SELECT position,record_id FROM links WHERE batch_id=? ORDER BY position',(b['id'],))]
            if actual!=expect: raise ValueError('batch links integrity')
            for i,rid in expect: links[rid].append({'batch_id':b['id'],'position':i,'miner':data['miner']})
        for r in rows:
            data=registry.load(r['payload'])
            if registry.digest(r['payload'])!=r['id'] or data['route']!=r['route'] or not links.get(r['id']): raise ValueError('record integrity')
            records[r['id']]={'record_id':r['id'],'record':data,'links':links[r['id']]}
        if set(links)!=set(records) or c.execute('PRAGMA foreign_key_check').fetchone(): raise ValueError('registry referential integrity')
        return list(records.values()),sum(len(b['raw']) for b in batch_rows),batches
    finally: c.close()

def read_tasks(store):
    if store is None: return []
    root=Path(store); c=open_ro(root/'industrial.sqlite3'); verified={}; tasks=[]; total=0
    def blob(h):
        nonlocal total
        if not isinstance(h,str) or not re.fullmatch('[a-f0-9]{64}',h): raise ValueError('bad blob id')
        if h not in verified:
            p=root/'blobs'/h; n=p.stat().st_size
            total+=n
            if total>64*1024*1024: raise ValueError('task blob budget exceeded')
            b=p.read_bytes()
            if registry.digest(b)!=h: raise ValueError('task blob integrity')
            verified[h]=b
        return verified[h]
    try:
        if c.execute('SELECT COALESCE(SUM(length(payload)),0) FROM auto_dispatch').fetchone()[0]>MAX_BYTES: raise ValueError('dispatch input bytes exceeded')
        rows=limited(c.execute('SELECT id,kind,origin,miner,version,payload FROM auto_dispatch ORDER BY id'),MAX_TASKS,'dispatch tasks')
        for row in rows:
            p=registry.load(row['payload'].encode()); kind=row['kind']; origin=row['origin']; h=p['raw_sha256']
            if sha(p)!=row['id'] or (p['kind'],p['origin'],p['miner'],p['schema'])!=(kind,origin,row['miner']+'-miner',row['version']) or p['status']!='CANDIDATE_UNVERIFIED': raise ValueError('dispatch integrity')
            blob(h)
            if kind=='notice':
                x=c.execute('SELECT n.hash,n.payload,n.pointer,j.source FROM notices n JOIN jobs j ON n.job=j.id WHERE n.id=?',(origin,)).fetchone()
                if not x or x['hash']!=h or x['source']!=p['source'] or x['pointer']!=p['pointer']: raise ValueError('notice provenance')
                evidence_hash=sha(registry.load(x['payload'].encode())); pointer=x['pointer']
            elif kind in ('assay','recovery'):
                rec=None; aid=origin
                if kind=='recovery':
                    rec=c.execute('SELECT origin,version,payload,state FROM auto_recovery WHERE id=?',(origin,)).fetchone()
                    if not rec or rec['origin']!=p['parent_assay'] or rec['state']!='CANDIDATES_RECOVERED' or sha([rec['origin'],rec['version']])!=origin: raise ValueError('recovery provenance')
                    aid=rec['origin']
                x=c.execute('SELECT a.hash AS assay_hash,d.hash,d.source,d.locator FROM assays a JOIN documents d ON a.document=d.id WHERE a.id=?',(aid,)).fetchone()
                if not x or x['hash']!=h or x['source']!=p['source']: raise ValueError('assay provenance')
                assay=registry.load(blob(x['assay_hash']))
                if assay['source_sha256']!=h: raise ValueError('assay source integrity')
                if rec:
                    r=registry.load(rec['payload'].encode())
                    if r['raw_sha256']!=h or r['origin']!=aid: raise ValueError('recovery source integrity')
                    evidence_hash=sha(r)
                else:
                    if p['pointer']!=x['locator']: raise ValueError('assay pointer integrity')
                    evidence_hash=x['assay_hash']
                pointer=x['locator']
            else: raise ValueError('unknown dispatch kind')
            tasks.append({'task_id':row['id'],'dispatch':p,'evidence_sha256':evidence_hash,'locator_or_pointer':pointer,'state':'AWAITING_MINER_BATCH'})
        return tasks
    finally: c.close()

def families(functions):
    text=' '.join(functions)
    return [k for k,p in FAMILIES.items() if re.search(p,text,re.I)] or ['unclassified']

def concentrate(records,tasks,batch_bytes,batches):
    groups={}; residues=[]; isolation=[]; measures=[]; usable=0; usable_groups=set()
    for item in records:
        r=item['record']; rid=item['record_id']; route=r['route']; claim=clean(r['claim']); key=sha([route,claim])
        g=groups.setdefault(key,{'group_id':key,'route':route,'normalized_claim':claim,'members':[],'families':[]})
        fs=families(r['functions']); g['families']=sorted(set(g['families']+fs)); g['members'].append(item)
        if route!='candidate': (isolation if route=='quarantine' else residues).append({'record_id':rid,'route':route,'reason':r['route_reason'],'state':'ISOLATED' if route=='quarantine' else 'AVAILABLE_FOR_REASSESSMENT'})
        if route=='candidate' and r['functions'] and r['next_checks'] and r['evidence_status'] in ('observed','inferred','hypothesis','unverified'):
            usable+=1; usable_groups.add(key)
        for i,m in enumerate(r.get('measurements',[])):
            n=normalize(m); n.update(record_id=rid,index=i,group_id=key,route=route,evidence_status=r['evidence_status']); measures.append(n)
            if n['state']!='NORMALIZED': (isolation if route=='quarantine' else residues).append({'record_id':rid,'measurement_index':i,'route':route,'reason':n['reason'],'state':'ISOLATED' if route=='quarantine' else 'AVAILABLE_FOR_REASSESSMENT'})
    gs=sorted(groups.values(),key=lambda g:g['group_id']); candidates=[g for g in gs if g['route']=='candidate']; suggestions=[]; truncated=False
    # Lexical suggestions only: never collapse paraphrases or infer equivalence.
    tokens={g['group_id']:set(re.findall(r'\w+',g['normalized_claim'].casefold())) for g in candidates}
    for a,b in itertools.combinations(candidates,2):
        x,y=tokens[a['group_id']],tokens[b['group_id']]
        if len(x&y)>=5 and 5*len(x&y)>=4*len(x|y):
            if len(suggestions)>=1000: truncated=True; break
            suggestions.append({'groups':[a['group_id'],b['group_id']],'intersection':len(x&y),'union':len(x|y),'state':'LEXICAL_REVIEW_ONLY'})
    comparable=collections.defaultdict(list)
    for m in measures:
        raw=m['original']; conditions=clean(raw['conditions']); quantity=clean(raw['quantity'])
        if m['state']=='NORMALIZED' and m['route']=='candidate' and quantity and conditions and conditions.casefold() not in ('unknown','inconnu','n/a','not specified','non précisé','unspecified','-'):
            comparable[(m['group_id'],quantity,conditions,m['dimension'],m['unit'])].append(m)
    discrepancies=[]
    for k,ms in sorted(comparable.items()):
        if len({m['value'] for m in ms})>1:
            discrepancies.append({'group_id':k[0],'quantity':k[1],'conditions':k[2],'dimension':k[3],'unit':k[4],'measurements':[{'record_id':m['record_id'],'index':m['index'],'value':m['value']} for m in ms],'state':'DIFFERENCE_REQUIRES_REVIEW'})
    return {'schema':VERSION,'input':{'batch_ids':batches,'record_ids':[r['record_id'] for r in records],'task_ids':[t['task_id'] for t in tasks]},'groups':gs,'measurements':measures,'lexical_review':suggestions,'lexical_review_truncated':truncated,'measurement_review':discrepancies,'terril':residues,'isolation':isolation,'pending_tasks':tasks,'metrics':{'records':len(records),'candidate_records':sum(i['record']['route']=='candidate' for i in records),'exact_groups':len(gs),'candidate_groups':len(candidates),'structurally_actionable_candidates':usable,'structurally_actionable_groups':len(usable_groups),'records_by_status':dict(collections.Counter(i['record']['evidence_status'] for i in records)),'batch_bytes':batch_bytes,'actionable_per_mib_batch':usable*1048576/batch_bytes if batch_bytes else None,'normalized_measurements':sum(m['state']=='NORMALIZED' for m in measures),'total_measurements':len(measures),'pending_dispatch_tasks':len(tasks),'residue_entries':len(residues),'isolated_entries':len(isolation)}}

def run(output,registry_store=None,mining_store=None):
    if registry_store is None and mining_store is None: raise ValueError('at least one input store required')
    records,n,batches=read_records(registry_store); tasks=read_tasks(mining_store)
    result=concentrate(records,tasks,n,batches); data=registry.canonical(result); ident=registry.digest(data)
    output=Path(output); output.mkdir(parents=True,exist_ok=True); p=output/(ident+'.json')
    if p.exists():
        if p.read_bytes()!=data: raise ValueError('existing snapshot integrity')
    else:
        fd,tmp=tempfile.mkstemp(dir=output)
        try:
            with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    return {'snapshot':str(p),'sha256':ident,'metrics':result['metrics']}

def verify(path):
    p=Path(path); b=p.read_bytes(); obj=registry.load(b)
    return p.stem==registry.digest(b) and obj.get('schema')==VERSION and registry.canonical(obj)==b
