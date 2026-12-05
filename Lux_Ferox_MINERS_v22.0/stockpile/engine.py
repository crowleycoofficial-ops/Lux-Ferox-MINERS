"""Append-only technology inventory. Candidates are not certified materials."""
import sqlite3
from pathlib import Path
from fractions import Fraction
import registry
from blast_furnace import engine as f
from refinery import engine as r
from alloy_lab import engine as a

VERSION='stockpile.v1'
KINDS={'primitive','profile','material','topology','bio_pattern','model','property','interface','composition','alloy','resource'}

def need(ok,msg): f.require(ok,msg)
def entry(kind,logical,payload,parents=(),families=(),state='UNVERIFIED'):
    need(kind in KINDS,'unknown kind')
    obj={'kind':kind,'logical_id':logical,'payload':payload,'parents':sorted(set(parents)), 'families':sorted(set(families)),'state':state}
    return {'version_id':f.sha(obj),**obj}

def derive(ref,alloy):
    need(ref['schema']==r.VERSION and alloy['schema']==a.VERSION and alloy['input_sha256']==f.sha(ref),'upstream mismatch')
    rows=[]; prims={}
    def add(*args,**kwargs):
        x=entry(*args,**kwargs); rows.append(x); return x['version_id']
    for p in ref['primitives']:
        raw=p['primitive']; pid=raw['primitive_id']; fam=raw['families']; need(pid not in prims,'duplicate primitive'); pv=add('primitive',pid,p,families=fam,state=p['state']); prims[pid]=(pv,fam)
        for profile in p['profiles']:
            d=profile['declaration']; attrs=d['attributes']; v=add('profile',profile['id'],profile,[pv],fam,profile['state'])
            if d['profile']=='biomimetic': add('bio_pattern',profile['id'],profile,[v],fam,profile['state'])
            else:
                if 'composition' in attrs: add('material',profile['id'],{'composition':attrs['composition'],'profile':profile},[v],fam,profile['state'])
                if 'geometry' in attrs: add('topology',profile['id'],{'geometry':attrs['geometry'],'profile':profile},[v],fam,profile['state'])
        for model in p['models']: add('model',model['id'],model,[pv],fam,model['state'])
        for i in p['intervals']:
            d=i['declaration']; add('property',i['id'],{'quantity':d['quantity'],'conditions':d['conditions'],'unit':i['unit'],'minimum':i['minimum'],'maximum':i['maximum'],'origin':i},[pv],fam,'DECLARED_BOUNDS_UNVERIFIED')
        # Resource constraints are preserved verbatim, not parsed into invented costs.
        for constraint in raw['constraints']: add('resource',f.sha([pid,constraint]),{'constraint':constraint},[pv],fam,'DECLARED_CONSTRAINT_UNVERIFIED')
    for port in ref['inherited_ports']:
        pv,fam=prims[port['primitive']]; add('interface',port['id'],port,[pv],fam,'DECLARED_INTERFACE_UNVERIFIED')
    for link in alloy['composition_candidates']:
        x,y=[prims[link[k]] for k in ('from','to')]; add('composition',link['id'],link,[x[0],y[0]],x[1]+y[1],link['state'])
    for study in alloy['studies']:
        parents=[prims[pid][0] for pid in study['primitive_ids']]; fam=[k for pid in study['primitive_ids'] for k in prims[pid][1]]
        for v in study['variants']:
            obj={'variant':v,'study_id':study['study_id'],'declaration':study['declaration'],'assumptions':study['assumptions'],'model':study['model'],'next_checks':study['next_checks'],'maturity':study['maturity'],'pareto':v['variant_id'] in study['pareto_ids']}
            # Rejected designs remain in the full snapshot/TERRIL, never in the usable inventory.
            if v['state']!='MODEL_FEASIBLE_UNVERIFIED': continue
            av=add('alloy',v['variant_id'],obj,parents,fam,v['state'])
            for k,unit in [('conductivity_W_mK','W/(m·K)'),('density_kg_m3','kg/m³')]:
                lo,hi=v['prediction'][k]; add('property',f.sha([v['variant_id'],k]),{'quantity':k,'conditions':study['declaration']['conditions'],'unit':unit,'minimum':lo,'maximum':hi,'origin':'model_prediction'},[av],fam,'MODEL_PREDICTION_UNVERIFIED')
    need(len(rows)<=50000,'inventory size limit'); need(len({x['version_id'] for x in rows})==len(rows),'duplicate entry')
    return sorted(rows,key=lambda x:x['version_id'])

def connect(path):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); db=sqlite3.connect(path); db.execute('PRAGMA foreign_keys=ON'); db.execute('PRAGMA journal_mode=WAL')
    db.executescript('''CREATE TABLE IF NOT EXISTS snapshots(id TEXT PRIMARY KEY,payload BLOB NOT NULL);
    CREATE TABLE IF NOT EXISTS entries(id TEXT PRIMARY KEY,logical_id TEXT NOT NULL,kind TEXT NOT NULL,payload BLOB NOT NULL);
    CREATE INDEX IF NOT EXISTS entry_lookup ON entries(kind,logical_id);
    CREATE TABLE IF NOT EXISTS memberships(snapshot TEXT REFERENCES snapshots(id),entry TEXT REFERENCES entries(id),PRIMARY KEY(snapshot,entry));'''); return db

def insert(db,table,key,raw,extra=()):
    old=db.execute(f'SELECT payload FROM {table} WHERE id=?',(key,)).fetchone()
    if old: need(old[0]==raw,'existing content mismatch'); return 0
    if table=='snapshots': db.execute('INSERT INTO snapshots VALUES (?,?)',(key,raw))
    else: db.execute('INSERT INTO entries VALUES (?,?,?,?)',(key,*extra,raw))
    return 1

def ingest(dbpath,alloy_path,refinery_path,furnace_path,concentrate_path,fd=None,rd=None,ad=None):
    need(a.verify(alloy_path,refinery_path,furnace_path,concentrate_path,fd,rd,ad),'upstream replay failure')
    ref,alloy=f.read(refinery_path),f.read(alloy_path); rows=derive(ref,alloy)
    # Full immutable snapshots retain rejected material, pending tasks and isolation independently of the search index.
    snap={'schema':VERSION,'refinery':ref,'alloy':alloy,'concentrate_sha256':Path(concentrate_path).stem,'furnace_sha256':Path(furnace_path).stem}; raw=registry.canonical(snap); sid=registry.digest(raw)
    db=connect(dbpath)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE'); ns=insert(db,'snapshots',sid,raw); ne=0
            for x in rows:
                ne+=insert(db,'entries',x['version_id'],registry.canonical(x),(x['logical_id'],x['kind']))
                db.execute('INSERT OR IGNORE INTO memberships VALUES (?,?)',(sid,x['version_id']))
        return {'snapshot_id':sid,'new_snapshots':ns,'new_entries':ne,'entries':len(rows),'kinds':{k:sum(x['kind']==k for x in rows) for k in sorted(KINDS)},'terril':len(alloy['terril']),'isolated':len(alloy['isolation'])}
    finally: db.close()

def get_snapshot(dbpath,sid):
    db=connect(dbpath)
    try:
        row=db.execute('SELECT payload FROM snapshots WHERE id=?',(sid,)).fetchone(); need(row is not None,'unknown snapshot'); need(registry.digest(row[0])==sid,'snapshot integrity'); return registry.load(row[0])
    finally: db.close()

def search(dbpath,sid,*,kind=None,family=None,text=None,quantity=None,unit=None,conditions=None,minimum=None,maximum=None,direction=None,domain=None,limit=100):
    need(type(limit) is int and 1<=limit<=1000,'limit'); need(kind is None or kind in KINDS,'kind')
    need(not any(v is not None for v in (quantity,unit,conditions,minimum,maximum,direction,domain)) or kind in ('property','interface'),'numeric/interface filter requires kind')
    if minimum is not None or maximum is not None: need(all(isinstance(x,str) and x.strip() for x in (quantity,unit,conditions)),'quantity, unit and conditions required for bounds')
    lo=f.number(minimum) if minimum is not None else None; hi=f.number(maximum) if maximum is not None else None
    need(lo is None or hi is None or lo<=hi,'reversed query interval')
    get_snapshot(dbpath,sid); db=connect(dbpath)
    try:
        found=[]
        for key,raw in db.execute('SELECT e.id,e.payload FROM entries e JOIN memberships m ON e.id=m.entry WHERE m.snapshot=? AND (? IS NULL OR e.kind=?) ORDER BY e.id',(sid,kind,kind)):
            x=registry.load(raw); need(x['version_id']==key and f.sha({k:v for k,v in x.items() if k!='version_id'})==key,'entry integrity')
            if family is not None and family not in x['families']: continue
            if text is not None and text.casefold() not in registry.canonical(x['payload']).decode().casefold(): continue
            if kind in ('property','interface'):
                p=x['payload']; d=p['declaration'] if kind=='interface' else p; n=p['normalized'] if kind=='interface' else p
                if any(v is not None and d.get(k)!=v for k,v in [('quantity',quantity),('conditions',conditions),('direction',direction),('domain',domain)]): continue
                if unit is not None and n['unit']!=unit: continue
                # Entire stored interval must satisfy requested bounds, not just overlap.
                if lo is not None and f.number(n['minimum'])<lo: continue
                if hi is not None and f.number(n['maximum'])>hi: continue
            found.append(x)
            if len(found)==limit: break
        return found
    finally: db.close()

def history(dbpath,kind,logical_id):
    need(kind in KINDS,'kind'); db=connect(dbpath)
    try:
        return [{'snapshot_id':s,'entry':registry.load(raw)} for s,raw in db.execute('SELECT m.snapshot,e.payload FROM entries e JOIN memberships m ON e.id=m.entry WHERE e.kind=? AND e.logical_id=? ORDER BY m.snapshot,e.id',(kind,logical_id))]
    finally: db.close()

def verify(dbpath):
    db=connect(dbpath); errors=[]; expected={}; links=set()
    try:
        for sid,raw in db.execute('SELECT id,payload FROM snapshots'):
            try:
                s=registry.load(raw); need(registry.digest(raw)==sid and s['schema']==VERSION and registry.canonical(s)==raw,'snapshot hash/schema')
                for x in derive(s['refinery'],s['alloy']):
                    key=x['version_id']; expected[key]=(x['logical_id'],x['kind'],registry.canonical(x)); links.add((sid,key))
            except Exception as e: errors.append(f'snapshot {sid}: {e}')
        actual={k:(l,t,p) for k,l,t,p in db.execute('SELECT id,logical_id,kind,payload FROM entries')}
        if actual!=expected: errors.append('entry index mismatch')
        if set(db.execute('SELECT snapshot,entry FROM memberships'))!=links: errors.append('membership mismatch')
        if db.execute('PRAGMA foreign_key_check').fetchall(): errors.append('foreign keys')
        return errors
    finally: db.close()
