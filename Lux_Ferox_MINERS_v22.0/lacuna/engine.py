"""Coverage audit of a fixed mathematical archive, not a general discovery engine."""
from cartographia import engine as c
from nidus_ferox.engine import require,sha
S='spatial_veritas/BENCHMARK_OFFLINE.json';R='revalorisatio/BENCHMARK_OFFLINE.json';M='morphostasis/BENCHMARK_OFFLINE.json';A='adaptatio/BENCHMARK_OFFLINE.json';G='morphogenesis_ii/BENCHMARK_OFFLINE.json'
MODES=(2,3,4);GRIDS=(24,48,72,96,144)

def run(graph,lineage):
    require(lineage['graph_sha256']==sha(graph),'wrong lineage')
    s,r,m,a,g=(c.load(x) for x in (S,R,M,A,G));linear={};nonlinear={}
    def add(store,key,name,path,v):store.setdefault(key,[]).append(c.ref(name,path,v))
    for grid,entries in s['report']['spectra'].items():
        for i,v in enumerate(entries):
            if grid!='continuum' and int(grid) in GRIDS and v['mode'] in MODES:add(linear,(int(grid),v['mode']),S,f'/report/spectra/{grid}/{i}',v)
    for i,v in enumerate(r['spectral_trials']):add(linear,(v['n'],v['mode']),R,f'/spectral_trials/{i}',v)
    for i,v in enumerate(a['spectral']):
        for j,t in enumerate(v['trials']):add(linear,(t['n'],v['mode']),A,f'/spectral/{i}/trials/{j}',t)
    for i,comp in enumerate(s['report']['comparisons']):
        for j,v in enumerate(comp['runs']):
            if v['nonlinear'] and v['diffusion']==[.05,1.] and v['profile'] in ('mode2','mode3','mode4'):add(nonlinear,(v['n'],int(v['profile'][-1])),S,f'/report/comparisons/{i}/runs/{j}',v)
    for i,v in enumerate(m['report']['experiments']):
        if v['nonlinear'] and v['diffusion']==[.05,1.] and v['profile'] in ('mode2','mode3','mode4'):add(nonlinear,(v['n'],int(v['profile'][-1])),M,f'/report/experiments/{i}',v)
    for i,field in enumerate(a['fields']):
        v=field['source'];require(sha(v)==field['source_sha256'],'source digest mismatch')
        if v['nonlinear'] and v['diffusion']==[.05,1.] and v['profile'] in ('mode2','mode3','mode4'):add(nonlinear,(v['n'],int(v['profile'][-1])),A,f'/fields/{i}/source',v)
    rows=[]
    for n in GRIDS:
        for k in MODES:
            for kind,store in [('LINEAR_SPECTRUM',linear),('NONLINEAR_TRAJECTORY',nonlinear)]:
                refs=store.get((n,k),[]);rows.append({'grid':n,'mode':k,'kind':kind,'status':'ARCHIVED' if refs else 'NOT_FOUND_IN_SELECTED_SOURCES','evidence':refs})
    gaps=[{'kind':'COVERAGE_GAP','grid':x['grid'],'mode':x['mode'],'observation':x['kind'],'status':x['status']} for x in rows if not x['evidence']]
    gaps.append({'kind':'PHYSICAL_VALIDATION_NOT_ESTABLISHED','source':c.ref(G,'/physical_validation',g['physical_validation']),'scope':'Exported abstract polylines only'})
    return {'schema':'lacuna.report.v1','lineage_sha256':sha(lineage),'coverage':rows,'residues':gaps,'metrics':{'cells':len(rows),'linear_archived':sum(x['kind']=='LINEAR_SPECTRUM' and bool(x['evidence']) for x in rows),'nonlinear_archived':sum(x['kind']=='NONLINEAR_TRAJECTORY' and bool(x['evidence']) for x in rows),'missing_cells':sum(not x['evidence'] for x in rows)},'physical_validation':False}
