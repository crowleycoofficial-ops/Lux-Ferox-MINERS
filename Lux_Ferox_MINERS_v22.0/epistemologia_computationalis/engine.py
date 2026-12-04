"""Fixed claim registry for the lot 150 benchmark; no arbitrary predicates or code changes."""
from autocorrectio.engine import digest
from critica_interna.engine import run as internal
from critica_externa.engine import run as external

def claims(a,b):
    rows=b['rows']; specs=(
        ('C150-01','LINEAR fits imply exact future', [k for k,r in rows.items() if r['models']['LINEAR']['fit_exact'] and not r['models']['LINEAR']['test_exact']]),
        ('C150-02','GEOMETRIC fits imply exact future',[k for k,r in rows.items() if r['models']['GEOMETRIC']['fit_exact'] and not r['models']['GEOMETRIC']['test_exact']]),
        ('C150-03','GEOMETRIC predictions satisfy passive bounds',[k for k,r in rows.items() if not r['models']['GEOMETRIC']['passive_bounds']]),
        ('C150-04','TWO_MODES exact whenever applicable',[k for k,r in rows.items() if r['models']['TWO_MODES']['status']=='EVALUATED' and not r['models']['TWO_MODES']['test_exact']]),
    )
    records=[]
    for ident,predicate,failures in specs:
        initial={'id':ident,'revision':0,'predicate':predicate,'status':'HYPOTHESIS'}
        applicable=[k for k,r in sorted(rows.items()) if ident!='C150-04' or r['models']['TWO_MODES']['status']=='EVALUATED']
        revised={'id':ident,'revision':1,'previous_sha256':digest(initial),'status':'REFUTED' if failures else 'NOT_REFUTED_ON_CORPUS','scope':applicable,'corpus_sha256':digest(rows),'witnesses':[{'case':k,'row_sha256':digest(rows[k])} for k in sorted(failures)]}
        records.append({'initial':initial,'revision':revised,'revision_sha256':digest(revised)})
    return {'schema':'epistemologia150.v1','claims':records,'refuted':sum(r['revision']['status']=='REFUTED' for r in records),'internal_audit_sha256':digest(a),'external_benchmark_sha256':digest(b),'physical_validation':False,'residues':['Exact fit on two times does not identify a future thermal curve.','Passive bounds alone do not ensure correct extrapolation.','A restricted model must abstain outside its declared domain; scores on unequal coverage are not directly comparable.']}

def run(prior):
    a=internal(prior);b=external()
    if not a['prior_audit']['valid'] or a['proper_score']['exact']!=a['proper_score']['checks']:raise ValueError('internal audit failed')
    return {'schema':'epistemologia.campaign150.v1','critica_interna':a,'critica_externa':b,'epistemologia_computationalis':claims(a,b)}
