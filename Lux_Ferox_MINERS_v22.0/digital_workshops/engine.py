"""Civil insulation workshops: geometry, model cross-check and durable receipts.
No external execution from untrusted input. No fabrication approval.
"""
from fractions import Fraction as Q
from pathlib import Path
import math, sqlite3, os, tempfile, decimal
import registry
from blast_furnace import engine as f
from stockpile import engine as s
from tech_forge import engine as forge

VERSION='workshops.v1'
CATALOG={
 'MECHANICA':'EXECUTABLE_GEOMETRY', 'MATERIA':'EXECUTABLE_DECLARED_PROPERTY_CHECK',
 'PHYSICA':'EXECUTABLE_1D_CONDUCTION', 'METROLOGIA':'EXECUTABLE_MODEL_COMPARISON',
 'FABRICA':'EXECUTABLE_VOLUME_ACCOUNTING_ONLY', 'LOGICA':'EXECUTABLE_REPLAY_CHECK',
 'MORPHOGENESIS':'NOT_IMPLEMENTED', 'BIOSYNTHESIS':'NOT_IMPLEMENTED',
 'ELECTRA':'NOT_IMPLEMENTED', 'AUTOMATA':'NOT_IMPLEMENTED'}

def need(ok,msg): f.require(ok,msg)
def dec(x):
    with decimal.localcontext() as ctx:
        ctx.prec=32
        return format(decimal.Decimal(x.numerator)/decimal.Decimal(x.denominator),'f')
def root_mm(area):
    with decimal.localcontext() as ctx:
        ctx.prec=32
        return format((decimal.Decimal(area.numerator)/decimal.Decimal(area.denominator)).sqrt()*1000,'f')

def geometry(d,phase_fraction):
    c=d['concept']; area=Q(c['area_m2']); t=Q(c['thickness_m']); x=phase_fraction
    need(area>0 and t>0 and 0<x<1,'invalid geometry')
    need(c['topology'] in ('series','parallel'),'unsupported topology')
    side=root_mm(area); thick=dec(t*1000); frac=dec(x)
    # Model square panel; for parallel case side-by-side phases extend across z.
    if c['topology']=='series':
        script='color("steelblue") cube([L,L,T*F]);\ncolor("orange") translate([0,0,T*F]) cube([L,L,T*(1-F)]);\n'
    else:
        script='color("steelblue") cube([L*F,L,T]);\ncolor("orange") translate([L*F,0,0]) cube([L*(1-F),L,T]);\n'
    scad='// Concept geometry only; units mm. No fabrication approval.\n'+f'L={side};\nT={thick};\nF={frac};\n'+script
    return {'shape':'square_panel_assumption','topology':c['topology'],'area_m2':str(area),'side_mm_decimal':side,'thickness_m':str(t),'phase_volumes_m3':[str(area*t*x),str(area*t*(1-x))],'scad':scad,'structural_analysis':'NOT_RUN'}

def solve_column(layers,n,hot=Q(1),cold=Q(0)):
    """Cell-centred finite volume, face conductance includes half-cell resistances.
    Solve tridiagonal system exactly, per unit area. Boundary temperatures in K
    relative to cold boundary; only temperature difference is meaningful here.
    """
    need(type(n) is int and 1<=n<=64,'cells per phase 1..64')
    cells=[]
    for thickness,k in layers:
        need(thickness>0 and k>0,'nonpositive model parameter')
        cells.extend([(thickness/n,k)]*n)
    g=[2*cells[0][1]/cells[0][0]]
    for (a,k),(b,l) in zip(cells,cells[1:]): g.append(1/(a/(2*k)+b/(2*l)))
    g.append(2*cells[-1][1]/cells[-1][0]); N=len(cells)
    diag=[g[i]+g[i+1] for i in range(N)]; rhs=[Q(0)]*N; rhs[0]+=g[0]*hot; rhs[-1]+=g[-1]*cold
    for i in range(1,N):
        w=-g[i]/diag[i-1]; diag[i]-=w*(-g[i]); rhs[i]-=w*rhs[i-1]
    T=[Q(0)]*N; T[-1]=rhs[-1]/diag[-1]
    for i in range(N-2,-1,-1): T[i]=(rhs[i]+g[i+1]*T[i+1])/diag[i]
    flux=[g[0]*(hot-T[0])]+[g[i]*(T[i-1]-T[i]) for i in range(1,N)]+[g[-1]*(T[-1]-cold)]
    return {'flux':flux[0], 'balance_error':max(abs(q-flux[0]) for q in flux),'cell_count':N,'temperatures':T}

def thermal(d,decl,x,n):
    t=Q(d['concept']['thickness_m']); phases=decl['phases']; bounds=[]
    for i in range(2):
        k,l=(Q(p['conductivity_W_mK'][i]) for p in phases)
        if d['concept']['topology']=='series':
            v=solve_column([(t*x,k),(t*(1-x),l)],n); flux=v['flux']; err=v['balance_error']; cnt=v['cell_count']
        else:
            a=solve_column([(t,k)],n); b=solve_column([(t,l)],n); flux=x*a['flux']+(1-x)*b['flux']; err=max(a['balance_error'],b['balance_error']); cnt=a['cell_count']+b['cell_count']
        bounds.append({'conductance_W_m2K':str(flux),'max_flux_imbalance_W_m2':str(err),'cells':cnt})
    return {'model':'CELL_CENTERED_FINITE_VOLUME_1D','delta_T_K':'1','cells_per_phase':n,'bounds':bounds,'scope':'steady scalar conduction, perfect contact, no lateral heat flow or surface films'}

def execute(d,alloy,n):
    v=alloy['variant']; x=Q(v['phase_1_fraction']); decl=alloy['declaration']; c=d['concept']; area=Q(c['area_m2']); t=Q(c['thickness_m'])
    need(decl['purpose']=='civil_building_insulation','unsupported workshop purpose')
    need(v['topology']==c['topology'] and Q(v['phase_2_fraction'])==1-x,'inconsistent topology/fractions')
    geom=geometry(d,x); volumes=list(map(Q,geom['phase_volumes_m3'])); bom=d['bill_of_materials']
    need(len(bom)==2 and volumes==[Q(b['volume_m3']) for b in bom] and [b['phase_record'] for b in bom]==[p['record_id'] for p in decl['phases']],'BOM mismatch')
    phase_mass=[[vol*Q(p['density_kg_m3'][i]) for i in range(2)] for vol,p in zip(volumes,decl['phases'])]; masses=[sum(p[i] for p in phase_mass) for i in range(2)]
    th=thermal(d,decl,x,n); th2=thermal(d,decl,x,2*n) if n<=32 else None
    u=[Q(z['conductance_W_m2K']) for z in th['bounds']]; ref=list(map(Q,c['prediction']['u_panel_W_m2K'])); err=[abs(a-b) for a,b in zip(u,ref)]; masserr=[abs(a-Q(b)) for a,b in zip(masses,c['prediction']['mass_kg'])]
    fluxerr=[Q(b['max_flux_imbalance_W_m2']) for b in th['bounds']]
    mesherr=None if th2 is None else [abs(a-Q(b['conductance_W_m2K'])) for a,b in zip(u,th2['bounds'])]
    checks=not any(err+masserr+fluxerr+(mesherr or []))
    return {'schema':'workshop.result.v1','concept_id':d['concept_id'],'dossier_sha256':f.sha(d),'stock_snapshot':d['stock_snapshot'],'state':'MODEL_CHECK_PASSED' if checks else 'MODEL_DISCREPANCY','maturity':c['maturity'],'MECHANICA':geom,'MATERIA':{'phase_records':decl['phases'],'biomimetic_reference':d['biomimetic_reference'],'physical_properties_verified':False},'PHYSICA':th,'METROLOGIA':{'conductance_absolute_error':list(map(str,err)),'mass_absolute_error_kg':list(map(str,masserr)),'mesh_refinement_absolute_error':None if mesherr is None else list(map(str,mesherr)),'experiment_plan':d['validation'],'experimental_validation':False},'FABRICA':{'ideal_volume_m3':str(area*t),'phase_mass_kg':[[str(z) for z in p] for p in phase_mass],'total_mass_kg':list(map(str,masses)),'manufacturing_energy':'UNKNOWN','cost':'UNKNOWN','waste':'UNKNOWN','fabrication_ready':False},'LOGICA':{'input_replay_required':True,'exact_rational_calculation':True},'unimplemented':sorted(k for k,v in CATALOG.items() if v=='NOT_IMPLEMENTED')}

def expected_outbox(result):
    rows={}
    for kind,items in [('terril',result['terril']),('workshop',result['dossiers'])]:
        for item in items:
            obj={'schema':'forge.outbox.v1','kind':kind,'stock_snapshot':result['stock_snapshot'],'request_sha256':result['request_sha256'],'item':item,'state':'PENDING'}; raw=registry.canonical(obj); rows[registry.digest(raw)]=raw
    return rows

def consume(db,sid,request,forge_snapshot,outbox,output,ledger,n=8):
    need(type(n) is int and 1<=n<=32,'cells per phase 1..32 (mesh refinement included)')
    need(forge.verify(forge_snapshot,db,sid,request),'forge snapshot replay failure')
    result=f.read(forge_snapshot); expected=expected_outbox(result)
    # Read-only source; no arbitrary commands accepted from payloads.
    with sqlite3.connect(Path(outbox).resolve().as_uri()+'?mode=ro',uri=True) as conn:
        # Only known hashes are eligible; missing expected rows fail closed.
        for key,raw in expected.items():
            row=conn.execute('SELECT payload FROM forge_outbox WHERE id=?',(key,)).fetchone(); need(row is not None and row[0]==raw,'missing or altered forge outbox entry')
    snap=s.get_snapshot(db,sid); entries={x['version_id']:x for x in s.derive(snap['refinery'],snap['alloy']) if x['kind']=='alloy'}
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    results=[]; residues=[]
    for key,raw in sorted(expected.items()):
        obj=registry.load(raw)
        if obj['kind']!='workshop': continue
        d=obj['item']; payload=entries[d['concept']['alloy_version']]['payload']; r=execute(d,payload,n); r['source_outbox_id']=key
        # SCAD is content-addressed, never used as an executable command here.
        scad=r['MECHANICA']['scad'].encode(); h=registry.digest(scad); path=output/(h+'.scad')
        if path.exists(): need(path.read_bytes()==scad,'SCAD integrity failure')
        else:
            fd,tmp=tempfile.mkstemp(dir=output)
            try:
                with os.fdopen(fd,'wb') as stream: stream.write(scad); stream.flush(); os.fsync(stream.fileno())
                os.replace(tmp,path)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        r['MECHANICA']['scad_sha256']=h; results.append(r)
        if r['state']!='MODEL_CHECK_PASSED': residues.append({'kind':'workshop_model_discrepancy','result':r})
        residues.append({'kind':'physical_validation_pending','concept_id':r['concept_id'],'next':r['METROLOGIA']['experiment_plan'],'biomimetic_reference':r['MATERIA']['biomimetic_reference']})
    # Preserve upstream forge residues too; no promotion of unverified material.
    inherited=[{'kind':'inherited_forge_residue','source_outbox_id':k,'item':registry.load(v)['item']} for k,v in sorted(expected.items()) if registry.load(v)['kind']=='terril']
    report={'schema':VERSION,'forge_snapshot':f.sha(result),'stock_snapshot':sid,'cells_per_phase':n,'catalog':CATALOG,'results':results,'terril':inherited+residues,'metrics':{'dossiers_processed':len(results),'model_checks_passed':sum(r['state']=='MODEL_CHECK_PASSED' for r in results),'scad_files':len({r['MECHANICA']['scad_sha256'] for r in results}),'residues':len(inherited+residues),'physical_validations':0}}
    path=f.persist(output,report); ledger=Path(ledger); ledger.parent.mkdir(parents=True,exist_ok=True); count=0
    with sqlite3.connect(ledger) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS workshop_receipts(id TEXT PRIMARY KEY,payload BLOB NOT NULL)')
        with conn:
            for k,raw in sorted(expected.items()):
                item=registry.load(raw); receipt={'schema':'workshops.receipt.v1','source_outbox_id':k,'report_sha256':path.stem,'kind':item['kind'],'state':'MODEL_PROCESSED' if item['kind']=='workshop' else 'PRESERVED_FOR_RECOVERY'}; data=registry.canonical(receipt); ident=registry.digest(data)
                old=conn.execute('SELECT payload FROM workshop_receipts WHERE id=?',(ident,)).fetchone()
                if old: need(old[0]==data,'receipt integrity')
                else: count+=conn.execute('INSERT INTO workshop_receipts VALUES(?,?)',(ident,data)).rowcount
    return {'snapshot':str(path),'sha256':path.stem,'metrics':report['metrics'],'receipts_inserted':count}
