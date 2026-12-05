"""Deterministic concept design for civil insulation panels; no fabrication certification."""
from fractions import Fraction as Q
from pathlib import Path
import sqlite3
import registry
from blast_furnace import engine as f
from stockpile import engine as s
VERSION='forge.v1'
MAX_VARIANTS=256
UNITS={'conductivity_W_mK':'W/(m·K)','density_kg_m3':'kg/m³'}

def need(ok,msg): f.require(ok,msg)
def positive(x):
    n=f.number(x); need(n>0,'positive value required'); return n

def request(raw):
    f.exact_keys(raw,'schema purpose conditions area_m2 thicknesses_m max_u_panel_W_m2K max_mass_kg')
    need(raw['schema']=='forge.request.v1' and raw['purpose']=='civil_building_insulation','unsupported design request')
    f.label(raw['conditions']); need(raw['conditions'].strip().casefold() not in ('unknown','inconnu','n/a','-','unspecified'),'explicit conditions required')
    a,u,m=map(positive,(raw['area_m2'],raw['max_u_panel_W_m2K'],raw['max_mass_kg']))
    grid=raw['thicknesses_m']; need(isinstance(grid,list) and 1<=len(grid)<=32,'thickness grid limit')
    ts=sorted(map(positive,grid)); need(len(set(ts))==len(ts),'duplicate thickness')
    return a,u,m,ts

def interval(p):
    lo,hi=map(positive,(p['minimum'],p['maximum'])); need(lo<=hi,'reversed property interval'); return lo,hi

def pareto(rows):
    vals={v['concept_id']:(Q(v['prediction']['u_panel_W_m2K'][1]),Q(v['prediction']['mass_kg'][1]),Q(v['thickness_m'])) for v in rows}
    return sorted(k for k,v in vals.items() if not any(w!=v and all(b<=a for a,b in zip(v,w)) for w in vals.values()))

def design(db,sid,raw):
    area,umax,mmax,ts=request(raw)
    need(not s.verify(db),'stockpile integrity failure')
    snap=s.get_snapshot(db,sid)
    # Derive from the immutable snapshot to avoid silent CLI search pagination or mixing snapshots.
    entries=s.derive(snap['refinery'],snap['alloy']); byid={x['version_id']:x for x in entries}
    reqid=f.sha(raw); candidates=[]; residuals=[]; dossiers=[]; count=0
    for alloy in sorted((x for x in entries if x['kind']=='alloy'),key=lambda x:x['version_id']):
        av=alloy['version_id']; p=alloy['payload']; d=p['declaration']
        if d['purpose']!=raw['purpose'] or d['conditions']!=raw['conditions']:
            residuals.append({'kind':'context_mismatch','alloy':av}); continue
        props={}
        for item in entries:
            if item['kind']!='property' or item['parents']!=[av]: continue
            q=item['payload']; k=q['quantity']
            if k in UNITS and q['unit']==UNITS[k] and q['conditions']==raw['conditions'] and q['origin']=='model_prediction':
                need(k not in props,'ambiguous property'); props[k]=item
        if set(props)!=set(UNITS):
            residuals.append({'kind':'missing_properties','alloy':av,'missing':sorted(set(UNITS)-set(props))}); continue
        k=interval(props['conductivity_W_mK']['payload']); rho=interval(props['density_kg_m3']['payload'])
        for t in ts:
            count+=1; need(count<=MAX_VARIANTS,'variant limit; partition requests')
            cid=f.sha([sid,reqid,av,str(t)])
            mass=[v*area*t for v in rho]; u=[v/t for v in k]
            failed=[name for name,hi,lim in [('panel_conductance',u[1],umax),('mass',mass[1],mmax)] if hi>lim]
            c={'concept_id':cid,'alloy_version':av,'property_versions':sorted(v['version_id'] for v in props.values()),'thickness_m':str(t),'area_m2':str(area),'topology':p['variant']['topology'],'prediction':{'u_panel_W_m2K':list(map(str,u)),'mass_kg':list(map(str,mass))},'failed_constraints':failed,'state':'MODEL_REJECTED' if failed else 'MODEL_FEASIBLE_UNVERIFIED','maturity':'T0'}
            candidates.append(c)
            if failed: residuals.append({'kind':'design_constraint_failure','concept':c})
    good=[c for c in candidates if not c['failed_constraints']]; front=pareto(good)
    for c in good:
        if c['concept_id'] not in front:
            residuals.append({'kind':'dominated_for_this_request','concept':c}); continue
        alloy=byid[c['alloy_version']]; p=alloy['payload']; v=p['variant']; volume=area*Q(c['thickness_m']); phases=[Q(v['phase_1_fraction']),Q(v['phase_2_fraction'])]
        need(sum(phases)==1 and min(phases)>0,'invalid volume fractions')
        bom=[{'phase_record':phase['record_id'],'volume_m3':str(volume*x),'material_specification':'UNVERIFIED'} for phase,x in zip(p['declaration']['phases'],phases)]
        dossiers.append({'schema':'forge.dossier.v1','concept_id':c['concept_id'],'stock_snapshot':sid,'request_sha256':reqid,'functions':['limit conductive heat transfer','limit mass','preserve declared material architecture'],'concept':c,'bill_of_materials':bom,'resource_plan':{'ideal_material_volume_m3':str(volume),'cost':'UNKNOWN','manufacturing_energy':'UNKNOWN','waste_allowance':'UNKNOWN'},'biomimetic_reference':p['declaration'].get('bio_transfer_record_id'),'assumptions':p['assumptions']+['panel-only conduction, no surface films or thermal bridges','no support, joints, moisture or installation mass included'],'workshop_tasks':[{'workshop':'MECHANICA','task':'evaluate panel geometry and structural integration'},{'workshop':'MATERIA','task':'verify phase properties and topology feasibility'},{'workshop':'PHYSICA','task':'compare numerical conduction model with analytical baseline'},{'workshop':'FABRICA','task':'assess civil manufacturing feasibility and material losses'}],'validation':['verify source material properties and context','measure heat transfer and mass on reference coupons','evaluate moisture, durability, fire behavior and structural integration independently','quantify fabrication cost and energy'],'state':'CONCEPT_ONLY_NOT_READY_FOR_FABRICATION'})
    if not good: residuals.append({'kind':'no_feasible_candidate','request_sha256':reqid,'next':'revisit stock, bounds and model scope'})
    result={'schema':VERSION,'stock_snapshot':sid,'request':raw,'request_sha256':reqid,'concepts':candidates,'pareto_ids':front,'dossiers':dossiers,'terril':residuals,'metrics':{'variants':len(candidates),'model_feasible':len(good),'pareto':len(front),'dossiers':len(dossiers),'residues':len(residuals),'experimentally_validated':0}}
    need(len(registry.canonical(result))<=f.MAX_BYTES,'output size limit'); return result

def queue(path,result):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); db=sqlite3.connect(path)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS forge_outbox(id TEXT PRIMARY KEY,payload BLOB NOT NULL)'); n=0
        with db:
            for kind,items in [('terril',result['terril']),('workshop',result['dossiers'])]:
                for item in items:
                    obj={'schema':'forge.outbox.v1','kind':kind,'stock_snapshot':result['stock_snapshot'],'request_sha256':result['request_sha256'],'item':item,'state':'PENDING'}; raw=registry.canonical(obj); key=registry.digest(raw)
                    old=db.execute('SELECT payload FROM forge_outbox WHERE id=?',(key,)).fetchone()
                    if old: need(old[0]==raw,'outbox integrity')
                    else: n+=db.execute('INSERT INTO forge_outbox VALUES(?,?)',(key,raw)).rowcount
        return n
    finally: db.close()

def run(db,sid,request_path,output,outbox=None):
    result=design(db,sid,f.read(request_path)); p=f.persist(output,result)
    return {'snapshot':str(p),'sha256':p.stem,'metrics':result['metrics'],'outbox_inserted':queue(outbox,result) if outbox else None}

def verify(path,db,sid,request_path):
    result=design(db,sid,f.read(request_path)); p=Path(path)
    return p.stem==f.sha(result) and p.read_bytes()==registry.canonical(result)
