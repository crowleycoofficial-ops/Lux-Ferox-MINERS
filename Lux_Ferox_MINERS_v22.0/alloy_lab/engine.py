"""Bounded, auditable civil engineering design exploration. No material certification."""
from fractions import Fraction as Q
from pathlib import Path
import sqlite3
import registry
from blast_furnace import engine as f
from refinery import engine as r

VERSION='alloy.v1'
EMPTY={'schema':'alloy.declarations.v1','studies':[]}
MAX_VARIANTS=256

def need(ok,msg): f.require(ok,msg)
def ratio(x): return f.number(x)
def interval(x):
    need(isinstance(x,list) and len(x)==2,'interval expected')
    a,b=map(ratio,x); need(0<a<=b,'positive ordered interval required'); return a,b

def layer_model(k1,k2,rho1,rho2,x,topology):
    """Ideal 1D two-phase laminate, perfect contact, steady scalar conduction."""
    need(0<x<1,'two nonzero fractions required')
    need(topology in ('series','parallel'),'unsupported topology')
    k=[]; rho=[]
    for i in range(2):
        a,b=k1[i],k2[i]
        k.append(x*a+(1-x)*b if topology=='parallel' else 1/(x/a+(1-x)/b))
        rho.append(x*rho1[i]+(1-x)*rho2[i])
    return {'conductivity_W_mK':list(map(str,k)),'density_kg_m3':list(map(str,rho))}

def pareto(rows):
    # Robust worst-case objectives: minimize upper conductivity and density.
    vals={a['variant_id']:(Q(a['prediction']['conductivity_W_mK'][1]),Q(a['prediction']['density_kg_m3'][1])) for a in rows}
    return sorted(k for k,v in vals.items() if not any(w!=v and all(b<=a for a,b in zip(v,w)) for w in vals.values()))

def explore(data,dec=None):
    dec=EMPTY if dec is None else dec
    need(data.get('schema')==r.VERSION,'refinery schema'); f.exact_keys(dec,'schema studies'); need(dec['schema']=='alloy.declarations.v1','declaration schema')
    need(isinstance(dec['studies'],list) and len(dec['studies'])<=32,'study limit')
    prim={p['primitive']['primitive_id']:p for p in data['primitives']}
    recordmap={rid:pid for pid,p in prim.items() for rid in p['primitive']['eligible_record_ids']}
    residues=[{'kind':'inherited','detail':x} for x in data['terril']]
    links=[]; studies=[]; seen=set(); count=0
    for e in data['inherited_edges']:
        if e['kind']!='INTERFACE_OVERLAP': continue
        a,b=e['from'],e['to']; need(a in prim and b in prim,'invalid interface reference')
        if a==b: continue
        # Keep direction and each original port pair; no unproven transitivity.
        links.append({'id':f.sha(e),'from':a,'to':b,'edge':e,'state':'COMPOSITION_HYPOTHESIS_ONLY',
                      'profile_ids':sorted(x['id'] for pid in (a,b) for x in prim[pid]['profiles']),
                      'checks':['coupled operating conditions','interface losses and stability','fabricability','independent baseline test']})
    for d in dec['studies']:
        f.exact_keys(d,'name purpose conditions phases fractions topologies bio_transfer_record_id max_conductivity max_density')
        for k in ('name','conditions'): f.label(d[k]); need(d[k].strip().lower() not in ('unknown','inconnu','n/a','unspecified','-'),'unknown study context')
        need(d['purpose']=='civil_building_insulation','unsupported study purpose')
        sid=f.sha(d); need(sid not in seen,'duplicate study'); seen.add(sid)
        phases=d['phases']; need(isinstance(phases,list) and len(phases)==2,'two phases required')
        props=[]
        for p in phases:
            f.exact_keys(p,'record_id pointer conductivity_W_mK density_kg_m3'); need(p['record_id'] in recordmap,'ineligible phase reference'); f.label(p['pointer'])
            props.append((interval(p['conductivity_W_mK']),interval(p['density_kg_m3'])))
        need(phases[0]['record_id']!=phases[1]['record_id'],'distinct records required')
        bio=d['bio_transfer_record_id']; bio_profile=[]
        if bio is not None:
            need(bio in recordmap,'ineligible biomimetic reference')
            bio_profile=[p for p in prim[recordmap[bio]]['profiles'] if p['declaration']['profile']=='biomimetic' and p['declaration']['record_id']==bio]
            need(bool(bio_profile),'biomimetic profile required')
        fr=d['fractions']; tops=d['topologies']; need(isinstance(fr,list) and 0<len(fr)<=32 and isinstance(tops,list) and 0<len(tops)<=2,'design grid limit')
        fr=list(map(ratio,fr)); need(len(set(fr))==len(fr) and all(0<x<1 for x in fr),'invalid fractions')
        need(all(t in ('series','parallel') for t in tops) and len(set(tops))==len(tops),'invalid topologies')
        limk,limrho=map(ratio,(d['max_conductivity'],d['max_density'])); need(limk>0 and limrho>0,'positive limits required')
        count+=len(fr)*len(tops); need(count<=MAX_VARIANTS,'variant limit; partition studies')
        rows=[]
        for x in sorted(fr):
            for top in sorted(tops):
                pred=layer_model(props[0][0],props[1][0],props[0][1],props[1][1],x,top)
                failed=[k for k,lim in [('conductivity_W_mK',limk),('density_kg_m3',limrho)] if Q(pred[k][1])>lim]
                vid=f.sha([sid,str(x),top]); row={'variant_id':vid,'phase_1_fraction':str(x),'phase_2_fraction':str(1-x),'topology':top,'prediction':pred,'failed_constraints':failed,'state':'MODEL_REJECTED' if failed else 'MODEL_FEASIBLE_UNVERIFIED'}; rows.append(row)
                if failed: residues.append({'kind':'model_constraint_failure','detail':{'study_id':sid,'variant':row}})
        if bio_profile and any(p['missing'] for p in bio_profile): residues.append({'kind':'biomimetic_transfer_gap','detail':{'study_id':sid,'profiles':bio_profile}})
        good=[a for a in rows if not a['failed_constraints']]
        studies.append({'study_id':sid,'declaration':d,'primitive_ids':sorted({recordmap[p['record_id']] for p in phases}|({recordmap[bio]} if bio else set())), 'biomimetic_profiles':bio_profile,'model':'IDEAL_1D_LAMINATE_DECLARED_INTERVALS','assumptions':['steady scalar conduction','perfect contact','two homogeneous phases','no convection or radiation','declared properties share conditions; not verified','density volume-weighted; no voids'], 'variants':rows,'pareto_ids':pareto(good),'next_checks':['verify source properties and conditions','measure interfacial resistance','compare to homogeneous control','validate fabrication and durability','validate any claimed biological transfer'], 'maturity':'T0'})
    out={'schema':VERSION,'input_sha256':f.sha(data),'declarations_sha256':f.sha(dec),'composition_candidates':links,'studies':studies,'terril':residues,'isolation':data['isolation'],'pending_tasks':data['pending_tasks'],'metrics':{'composition_candidates':len(links),'studies':len(studies),'variants':count,'model_feasible':sum(not v['failed_constraints'] for s in studies for v in s['variants']),'pareto_candidates':sum(len(s['pareto_ids']) for s in studies),'residues':len(residues),'scientifically_validated':0}}
    need(len(registry.canonical(out))<=f.MAX_BYTES,'output size limit'); return out

def queue(path,result):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); db=sqlite3.connect(path)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS alloy_outbox(id TEXT PRIMARY KEY,payload BLOB NOT NULL)'); n=0
        with db:
            for kind,items in [('terril',result['terril']),('pending_miner',result['pending_tasks'])]:
                for item in items:
                    raw=registry.canonical({'schema':'alloy.outbox.v1','kind':kind,'input_sha256':result['input_sha256'],'item':item,'state':'AWAITING_REVIEW'}); key=registry.digest(raw)
                    old=db.execute('SELECT payload FROM alloy_outbox WHERE id=?',(key,)).fetchone()
                    if old: need(old[0]==raw,'outbox integrity')
                    else: n+=db.execute('INSERT INTO alloy_outbox VALUES(?,?)',(key,raw)).rowcount
        return n
    finally: db.close()

def replay(refinery_path,furnace_path,concentrate_path,furnace_declarations=None,refinery_declarations=None,declarations=None):
    need(r.verify(refinery_path,furnace_path,concentrate_path,furnace_declarations,refinery_declarations),'refinery replay failure')
    return explore(f.read(refinery_path),f.read(declarations) if declarations else None)

def run(refinery_path,furnace_path,concentrate_path,output,furnace_declarations=None,refinery_declarations=None,declarations=None,outbox=None):
    result=replay(refinery_path,furnace_path,concentrate_path,furnace_declarations,refinery_declarations,declarations); p=f.persist(output,result)
    return {'snapshot':str(p),'sha256':p.stem,'metrics':result['metrics'],'outbox_inserted':queue(outbox,result) if outbox else None}

def verify(path,refinery_path,furnace_path,concentrate_path,furnace_declarations=None,refinery_declarations=None,declarations=None):
    result=replay(refinery_path,furnace_path,concentrate_path,furnace_declarations,refinery_declarations,declarations); p=Path(path)
    return p.stem==f.sha(result) and p.read_bytes()==registry.canonical(result)
