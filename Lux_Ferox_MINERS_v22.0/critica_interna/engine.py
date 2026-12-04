"""Finite mathematical audit of lot 147 and proper-score identities."""
from fractions import Fraction as F
from autocorrectio.engine import CLAIMS,digest
from memoria_adaptiva.engine import RULES
from introspectio.engine import METRICS

def audit_prior(report):
    rows=report['metaheuristica']['test_rows']
    records=report['autocorrectio']['claims']
    checks=[]
    for (ident,a,b,m),record in zip(CLAIMS,records):
        initial,revision=record['initial'],record['revision']
        witnesses=[{'scenario':k,'left':row[a][m],'right':row[b][m],'row_sha256':digest(row)} for k,row in sorted(rows.items()) if F(row[a][m])>F(row[b][m])]
        expected={'id':ident,'revision':0,'predicate':f'{a} {m} <= {b} {m} for every scenario','status':'HYPOTHESIS'}
        good=(initial==expected and revision['previous_sha256']==digest(initial) and record['revision_sha256']==digest(revision) and revision['corpus_sha256']==digest(rows) and revision['scope']==sorted(rows) and revision['revision']==1 and revision['witnesses']==witnesses and revision['counterexample_count']==len(witnesses) and revision['status']==('REFUTED' if witnesses else 'NOT_REFUTED_ON_CORPUS'))
        checks.append({'id':ident,'valid':good,'witness_count':len(witnesses)})
    domain=all(set(row)==set(RULES) and all(0<=F(row[r][m])<=1 for r in RULES for m in METRICS) for row in rows.values())
    return {'records':checks,'score_domain_valid':domain,'valid':len(records)==len(CLAIMS)==len(checks) and bool(rows) and domain and all(c['valid'] for c in checks),'source_sha256':digest(report)}

def proper_score():
    rows=[]
    for p in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
        for q in (F(0),F(1,5),F(2,5),F(3,5),F(4,5),F(1),p):
            direct=p*(1-q)**2+(1-p)*q*q
            base=p*(1-p);gap=(q-p)**2
            rows.append({'p':str(p),'q':str(q),'expected_brier':str(direct),'irreducible':str(base),'excess':str(gap),'identity':direct==base+gap})
    return {'rows':rows,'checks':len(rows),'exact':sum(r['identity'] for r in rows),'analytic_identity':'E[(q-Y)^2]=p(1-p)+(q-p)^2 for Bernoulli(p).','minimum':'q=p','scope':'Bernoulli predictive scoring, not hidden-state identification'}

def run(prior):
    return {'schema':'critica.interna148.v1','prior_audit':audit_prior(prior),'proper_score':proper_score()}
