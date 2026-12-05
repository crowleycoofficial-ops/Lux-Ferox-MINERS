"""Two fixed single-edge perturbations of each historical partitioned graph."""
from heterodoxia.engine import canonical,features,evaluate,HYPOTHESES

def run(source):
    keys={(c['n'],tuple(map(tuple,c['edges']))) for c in source['cases']};rows=[]
    for c in source['cases']:
        n=c['n'];old=set(map(tuple,c['edges']))
        for kind,edge in [('internal',(0,1)),('cross',(0,n//2))]:
            e=canonical(n,tuple(sorted(old^{edge})));q=evaluate({'id':c['id']+':'+kind,'n':n,'edges':e,'features':features(n,e)})
            rows.append({'source':c['id'],'n':n,'kind':kind,'edge':list(edge),'action':'remove' if edge in old else 'add','before':c['commutes'],'after':q['commutes'],'before_refutes':c['refutes'],'after_refutes':q['refutes'],'after_edges':q['edges'],'after_defect':q['defect'],'witness':q['witness'],'historical_overlap':(n,e) in keys,'canonical_defect_matrix_unchanged':c['defect']==q['defect']})
    summary=[]
    for k in ('internal','cross'):
        rr=[r for r in rows if r['kind']==k];unique={(r['n'],tuple(map(tuple,r['after_edges']))) for r in rr}
        summary.append({'kind':k,'occurrences':len(rr),'unique_after':len(unique),'new_distinct':len(unique-keys),'changed_truth':sum(r['before']!=r['after'] for r in rr),'true_to_false':sum(r['before'] and not r['after'] for r in rr),'false_to_true':sum(not r['before'] and r['after'] for r in rr),'hypothesis_refutations_changed':sum(r['before_refutes']!=r['after_refutes'] for r in rr),'h4_refutations':sum(HYPOTHESES[3] in r['after_refutes'] for r in rr)})
    return {'schema':'perturbatio.fixed.v1','rows':rows,'summary':summary,'scope':'fixed canonical representative and one predetermined edge per class; not exhaustive for six vertices or all edge changes','residues':[{'kind':'nominal_cost','detail':'Edge-weighted cost is illustrative, not measured physical resources.'},{'kind':'duplicate_evidence','detail':'Repetition does not establish independent evidence.'},{'kind':'perturbation_scope','detail':'Canonical representative and fixed edge choices limit generalization; H4 applies to equal-size two-block undirected unweighted graphs.'}]}
