"""Group explicit provenance; equal content and independent evidence are different notions."""
from collections import defaultdict
from cartographia import engine as c
from nidus_ferox.engine import require,sha
from memoria_scientifica.engine import residues

def run(graph):
    require(graph['schema']=='cartographia.report.v1' and graph['corpus_sha256']==sha(c.CORPUS),'wrong graph')
    groups=defaultdict(list)
    # Count only declared residue arrays, excluding MEMORIA's index (references, not new residues).
    for name in c.DOCS:
        for path,value in residues(c.load(name)):
            groups[sha(value)].append(c.ref(name,path,value))
    repeated=[{'content_sha256':k,'occurrences':v,'files':sorted({x['file'] for x in v}),'independence':'NOT_ESTABLISHED'} for k,v in sorted(groups.items()) if len(v)>1]
    claims=c.load('episteme/BENCHMARK_OFFLINE.json')['claims'];rows=[]
    for x in claims:
        refs=x['evidence']; [c.resolve(r) for r in refs]
        rows.append({'claim_id':x['id'],'status':x['status'],'references':refs,'distinct_files':sorted({r['file'] for r in refs}),'independence':'NOT_ESTABLISHED'})
    overlaps=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            exact=sorted({(r['file'],r['pointer']) for r in a['references']} & {(r['file'],r['pointer']) for r in b['references']})
            files=sorted(set(a['distinct_files']) & set(b['distinct_files']))
            if files:overlaps.append({'claims':[a['claim_id'],b['claim_id']],'shared_files':files,'shared_exact_targets':[list(t) for t in exact]})
    return {'schema':'genealogia.report.v1','graph_sha256':sha(graph),'duplicate_groups':repeated,'claims':rows,'claim_overlaps':overlaps,'metrics':{'residue_occurrences':sum(map(len,groups.values())),'distinct_residues':len(groups),'repeated_groups':len(repeated),'cross_file_repeated_groups':sum(len(x['files'])>1 for x in repeated),'claim_references':sum(len(x['references']) for x in rows),'claim_pairs_sharing_files':len(overlaps),'claim_pairs_sharing_exact_targets':sum(bool(x['shared_exact_targets']) for x in overlaps),'independent_confirmations_established':0},'physical_validation':False}
