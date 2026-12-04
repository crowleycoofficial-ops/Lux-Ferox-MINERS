"""Local experimental manager. All upstream data is replayed, never executed as code."""
from pathlib import Path
from fractions import Fraction
import sqlite3, math, sys, platform
import numpy, scipy, skimage
import registry
from blast_furnace import engine as f
from digital_workshops import engine as w
from stockpile import engine as stock
from . import solvers as v

VERSION='virtual.labs.v1'
CATALOG={'MECHANICAL LAB':'two-bar linear FEM benchmark','THERMAL LAB':'2D stationary FVM, coupled to lot 13','ELECTRONIC LAB':'RC transient ODE, independent synthetic benchmark','ROBOTICS LAB':'planar kinematics, independent synthetic benchmark','MATERIAL LAB':'effective thermal conductance, via THERMAL LAB','META LAB':'geometry only; effective wave/mechanical properties NOT_RUN','MORPHOGENESIS LAB':'gyroid surface mesh','EVOLUTION LAB':'NOT_IMPLEMENTED','EXPERIMENT MANAGER':'durable results and recovery queue','DIGITAL TWIN':'scene manifest only; no live sync'}

def number(s): return float(Fraction(s))
def require(ok,msg): f.require(ok,msg)
def publish(output, data): return f.persist(output,data)

def run(db,sid,request,forge_snapshot,outbox,workshop_snapshot,output,ledger):
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    path=Path(workshop_snapshot); data=f.read(path)
    require(path.stem==f.sha(data) and path.read_bytes()==registry.canonical(data) and data.get('schema')==w.VERSION,'workshop snapshot integrity')
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); replay=w.consume(db,sid,request,forge_snapshot,outbox,t/'work',t/'receipts.db',data['cells_per_phase'])
        require(replay['sha256']==path.stem,'workshop replay mismatch')
    forge=f.read(forge_snapshot); dossiers={d['concept_id']:d for d in forge['dossiers']}; snap=stock.get_snapshot(db,sid)
    entries={x['version_id']:x['payload'] for x in stock.derive(snap['refinery'],snap['alloy']) if x['kind']=='alloy'}
    results=[]; residues=[]; scene=[]
    for r in data['results']:
        d=dossiers[r['concept_id']]; c=d['concept']; a=entries[c['alloy_version']]; x=number(a['variant']['phase_1_fraction']); phases=a['declaration']['phases']; width=math.sqrt(number(c['area_m2'])); thick=number(c['thickness_m'])
        runs=[]
        for i in range(2):
            k1,k2=[number(p['conductivity_W_mK'][i]) for p in phases]; base=v.panel(width,thick,x,c['topology'],k1,k2,8); fine=v.panel(width,thick,x,c['topology'],k1,k2,16); ref=number(r['PHYSICA']['bounds'][i]['conductance_W_m2K']); err=abs(fine['conductance_W_m2K']-ref); mesh=abs(fine['conductance_W_m2K']-base['conductance_W_m2K']); passed=err<=1e-8*max(1,abs(ref)) and mesh<=1e-8*max(1,abs(ref)) and max(base['balance_W_per_m'],fine['balance_W_per_m'])<=1e-8*max(1,abs(ref*width))
            runs.append({'bound':i,'coarse':base,'fine':fine,'reference_W_m2K':ref,'absolute_error_W_m2K':err,'mesh_change_W_m2K':mesh,'check_passed':bool(passed)})
        result={'kind':'panel_thermal_2d','concept_id':r['concept_id'],'source_dossier_sha256':r['dossier_sha256'],'source_workshop_sha256':path.stem,'runs':runs,'physical_validation':False,'maturity':r['maturity'],'state':'MODEL_CHECK_PASSED' if all(x['check_passed'] for x in runs) else 'MODEL_DISCREPANCY'}
        results.append(result); scene.append({'concept_id':r['concept_id'],'shape':'square_panel','dimensions_m':[width,width,thick],'phase_1_fraction':x,'topology':c['topology'],'scad_sha256':r['MECHANICA']['scad_sha256'],'experiment_id':f.sha(result)})
        residues.append({'kind':'physical_validation_pending','concept_id':r['concept_id'],'next':r['METROLOGIA']['experiment_plan'],'biomimetic_reference':r['MATERIA']['biomimetic_reference']})
        if result['state']!='MODEL_CHECK_PASSED': residues.append({'kind':'numerical_discrepancy','result':result})
    # Separate independent synthetic benchmarks; no linkage to a material claim.
    tr=v.truss(); rc=v.rc(); robot=v.robot(); geom=v.gyroid(); mesh_path=publish(output,{'schema':'virtual.mesh.v1',**geom})
    extra=[('mechanical_truss',tr,tr['error_m']<1e-12 and tr['force_balance_N']<1e-9),('electronic_rc',rc,rc['maximum_error_V']<1e-8),('robot_kinematics',robot,robot['jacobian_max_error_m_per_rad']<1e-7),('gyroid_geometry',{'mesh_sha256':mesh_path.stem,'vertices':len(geom['vertices']),'faces':len(geom['faces']),'scope':geom['scope']},len(geom['faces'])>0)]
    for kind,r,passed in extra:
        result={'kind':kind,'corpus':'synthetic_independent','result':r,'state':'MODEL_CHECK_PASSED' if passed else 'MODEL_DISCREPANCY','physical_validation':False}; results.append(result)
        if not passed: residues.append({'kind':'numerical_discrepancy','result':result})
    residues.append({'kind':'meta_geometry_only','mesh_sha256':mesh_path.stem,'next':['finite wall thickness','periodic boundary conditions','homogenization','mesh convergence','physical testing']})
    residues += [{'kind':'inherited_workshop_residue','item':r} for r in data['terril']]
    scene_path=publish(output,{'schema':'virtual.scene.v1','scope':'static geometry manifest only','panels':scene,'gyroid_mesh_sha256':mesh_path.stem,'source_workshop_sha256':path.stem})
    report={'schema':VERSION,'source_workshop_sha256':path.stem,'stock_snapshot':sid,'environment':{'python':platform.python_version(),'numpy':numpy.__version__,'scipy':scipy.__version__,'scikit_image':skimage.__version__},'catalog':CATALOG,'results':results,'terril':residues,'scene_sha256':scene_path.stem,'metrics':{'experiments':len(results),'model_checks_passed':sum(r['state']=='MODEL_CHECK_PASSED' for r in results),'panels':len(scene),'physical_validations':0,'residues':len(residues)}}
    report_path=publish(output,report); ledger=Path(ledger); ledger.parent.mkdir(parents=True,exist_ok=True); count=0
    with sqlite3.connect(ledger) as c:
        c.execute('CREATE TABLE IF NOT EXISTS virtual_ledger(id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload BLOB NOT NULL)')
        with c:
            for kind,rows in [('experiment',results),('terril',residues)]:
                for obj in rows:
                    raw=registry.canonical({'schema':'virtual.receipt.v1','report':report_path.stem,'kind':kind,'item':obj}); key=registry.digest(raw); old=c.execute('SELECT kind,payload FROM virtual_ledger WHERE id=?',(key,)).fetchone()
                    if old: require(old==(kind,raw),'ledger integrity failure')
                    else: count+=c.execute('INSERT INTO virtual_ledger VALUES(?,?,?)',(key,kind,raw)).rowcount
    return {'snapshot':str(report_path),'sha256':report_path.stem,'scene_sha256':scene_path.stem,'mesh_sha256':mesh_path.stem,'metrics':report['metrics'],'receipts_inserted':count}
