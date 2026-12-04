"""Fixed offline teaching lab: shared public mathematical methods, not access to restricted data."""
from decimal import Decimal, localcontext
from fractions import Fraction
from formalis.engine import FormalisWorld, run as formal_run
from heuristica.engine import solve
from incertitudo.engine import T0, AMBIENT
from nidus_ferox.engine import require, sha, branch_name

MODEL='analogia.fixed_public_decay.v1'
P={'suite':'fixed_public_v1'}
# Fixed educational catalog. Local namespaces are an experimental visibility condition,
# not security boundaries. No network, external catalogs, or arbitrary programs.
METHODS=(('thermal','closed_form',1),('rc','rk4',8),('abstract_decay','euler',32))
TARGETS=(('thermal',20,1500,'K'),('rc',12,10,'V'),('abstract_decay',1,60,'1'),
         ('quadratic',1,60,'1'),('forced_thermal',20,1500,'K'))
TIMES=(Fraction(1,2),Fraction(1),Fraction(2))
TOL=1e-6

def validate(p):
    require(isinstance(p,dict) and p==P,'invalid fixed suite')
    return dict(p)

def prediction(method,n,tau,scale):
    # HEURISTICA solves for initial amplitude T0-AMBIENT. Its linearity permits
    # normalization and a change of amplitude; no physical units are transferred.
    raw,work,_=solve(method,n,tau.denominator,tau.numerator,1)
    ratio=raw/(T0-AMBIENT)
    with localcontext() as ctx:
        ctx.prec=70
        ref=(-Decimal(tau.numerator)/Decimal(tau.denominator)).exp()
        err=float(abs(Decimal.from_float(ratio)-ref))
    return {'tau':str(tau),'ratio':ratio,'reference_ratio':str(ref),'error_ratio':err,
            'physical_value':scale*ratio,'work':work}

def run(parameters):
    p=validate(parameters); formal=formal_run({'suite':'fixed_civil_v1'})
    spec={s['name']:s for s in formal['specimens']}; matrix=[]
    for target,scale,ts,unit in TARGETS:
        for origin,method,n in METHODS:
            a,b=spec[origin],spec[target]
            match=a['status']==b['status']=='NORMALIZED' and a['canonical']==b['canonical']
            row={'origin':origin,'target':target,'method':method,'resolution':n,
                 'local':origin==target,'source_signature':a['signature'],'target_signature':b['signature'],
                 'source_assumptions':a['assumptions'],'target_assumptions':b['assumptions'],
                 'status':'EXACT_NORMALIZED_RHS_EQUAL' if match else 'DIFFERENT_NORMALIZED_RHS'}
            if match:
                rows=[{**prediction(method,n,t,scale),'time_s':str(ts*t),'unit':unit} for t in TIMES]
                err=max(r['error_ratio'] for r in rows)
                row.update(observations=rows,max_error_ratio=err,tolerance_met=err<=TOL)
            matrix.append(row)
    def summary(shared):
        visible=[r for r in matrix if shared or r['local']]
        eligible=[r for r in visible if r['status']=='EXACT_NORMALIZED_RHS_EQUAL']
        qualified=[r for r in eligible if r['tolerance_met']]
        return {'visible_pairs':len(visible),'eligible_pairs':len(eligible),'qualified_pairs':len(qualified),
                'targets_with_method':len({r['target'] for r in eligible}),
                'targets_with_tolerance':len({r['target'] for r in qualified}),
                'cross_domain_qualified':sum(not r['local'] for r in qualified)}
    return {'schema':'analogia.report.v1','model':MODEL,'parameters':p,
            'formalis_sha256':sha(formal),'physical_validation':False,'tolerance_ratio':TOL,
            'catalog':[{'origin':o,'method':m,'resolution':n} for o,m,n in METHODS],
            'comparisons':matrix,'metrics':{'fragmented':summary(False),'shared':summary(True)},
            'residues':[{'kind':'DIFFERENT_RHS','origin':r['origin'],'target':r['target'],'method':r['method']} for r in matrix if r['status']=='DIFFERENT_NORMALIZED_RHS']+
                       [{'kind':'TOLERANCE_NOT_MET','origin':r['origin'],'target':r['target'],'error_ratio':r['max_error_ratio']} for r in matrix if r.get('tolerance_met') is False]+
                       [{'kind':'SCOPE','note':'Fixed synthetic public catalog; equivalence is normalized scalar RHS with declared substitutions, not physical identity. Qualification at three times only; no general error guarantee.'}]}

class AnalogiaWorld(FormalisWorld):
    def run_analogia(self,branch,expected,parameters):
        p=validate(parameters);branch=branch_name(branch);slot='analogia:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot];require(self.get(c,rid)==run(p),'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            r=run(p);rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_analogia(self):
        result=self.verify_formalis();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('analogia:'):continue
                    r=self.get(c,rid);require(slot=='analogia:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'analogia_reports':len(seen),'analogia_replay':'PASS'}
