"""Compare fixed methods on the passive cooling specimen of INVENTIO."""
import math
from decimal import Decimal, localcontext
from fractions import Fraction
from inventio.engine import InventioWorld, HYPOTHESES, predictions
from incertitudo.engine import T0, AMBIENT
from nidus_ferox.engine import require, sha, branch_name

MODEL='heuristica.passive_cooling.v1'
METHODS={'closed_form':(1,), 'euler':(8,32,128,512), 'rk4':(8,32,128,512), 'taylor':(4,8,12,16)}
TIMES=(600,1800)


def validate(p):
    require(isinstance(p,dict) and set(p)=={'method','resolution'},'invalid parameters')
    require(isinstance(p['method'],str) and p['method'] in METHODS,'invalid method')
    require(type(p['resolution']) is int and p['resolution'] in METHODS[p['method']],'invalid resolution')
    return dict(p)


def reference(c,g,t):
    with localcontext() as ctx:
        ctx.prec=70
        return Decimal(T0-AMBIENT)*(-Decimal(g)*Decimal(t)/Decimal(c)).exp()


def solve(method,n,c,g,t):
    """Return excess K, work counters and exact Taylor truncation bound (if applicable)."""
    x=Fraction(g*t,c); initial=T0-AMBIENT
    if method=='closed_form':
        return initial*math.exp(-float(x)),{'exp_calls':1,'rhs_calls':0,'series_terms':0},None
    if method=='taylor':
        term=Fraction(1); total=term
        for k in range(1,n+1):
            term*= -x/k; total+=term
        # Taylor theorem: exp(-xi) <= 1 on [0,x]. Bound is exact for rational x.
        bound=abs(Fraction(initial)*term*x/(n+1))
        return float(initial*total),{'exp_calls':0,'rhs_calls':0,'series_terms':n+1},bound
    z=float(x)/n; y=float(initial)
    if method=='euler':
        for _ in range(n): y+=-z*y
        return y,{'exp_calls':0,'rhs_calls':n,'series_terms':0},None
    if method=='rk4':
        for _ in range(n):
            k1=-z*y; k2=-z*(y+k1/2); k3=-z*(y+k2/2); k4=-z*(y+k3)
            y+=(k1+2*k2+2*k3+k4)/6
        return y,{'exp_calls':0,'rhs_calls':4*n,'series_terms':0},None
    raise ValueError('invalid method')


def run(parameters):
    p=validate(parameters); table=predictions(); rows=[]
    for h,(c,g) in HYPOTHESES.items():
        for t in TIMES:
            y,work,bound=solve(p['method'],p['resolution'],c,g,t)
            ref=reference(c,g,t)
            with localcontext() as ctx:
                ctx.prec=70
                err=float(abs(Decimal.from_float(y)-ref))
            sensor='early_temperature' if t==600 else 'late_temperature'
            upstream=table[sensor]['means'][h]
            require(abs(float(ref)+AMBIENT-upstream)<1e-10,'reference mismatch')
            q=c*(T0-AMBIENT-y)
            require(0<=y<=T0-AMBIENT,'nonphysical temperature')
            rows.append({'hypothesis':h,'time_s':t,'excess_K':y,'reference_excess_K':str(ref),
                         'error_K':err,'heat_J':q,'balance_J':c*y+q-c*(T0-AMBIENT),
                         'reference_source':'inventio.predictions','work':work,
                         'taylor_truncation_bound_K':str(bound) if bound is not None else None})
    maxerr=max(r['error_K'] for r in rows)
    return {'schema':'heuristica.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
            'inventio_predictions_sha256':sha(table),'observations':rows,
            'metrics':{'max_error_K':maxerr,'max_abs_balance_J':max(abs(r['balance_J']) for r in rows),
                       'tolerances_met':{str(t):maxerr<=t for t in (0.1,0.001,1e-6)},
                       'work':{k:sum(r['work'][k] for r in rows) for k in rows[0]['work']}},
            'residues':[{'kind':'MODEL_LIMIT','note':'Passive linear cooling only; numerical comparison, no physical calibration.'},
                        {'kind':'METHOD_ERROR','max_error_K':maxerr}]}


class HeuristicaWorld(InventioWorld):
    def run_heuristica(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='heuristica:'+sha({'model':MODEL,'parameters':p}); cost=1
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'report mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
            r=run(p); rid=self.put(c,r); s['entities'][slot]=rid
            for item in r['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1
            head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':cost}

    def verify_heuristica(self):
        result=self.verify_inventio(); seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('heuristica:'): continue
                    r=self.get(c,rid); p=validate(r['parameters'])
                    require(slot=='heuristica:'+sha({'model':MODEL,'parameters':p}),'slot mismatch')
                    if rid not in seen: require(r==run(p),'report replay mismatch'); seen.add(rid)
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'heuristica_reports':len(seen),'heuristica_replay':'PASS'}
