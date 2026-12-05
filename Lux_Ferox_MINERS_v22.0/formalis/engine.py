"""Exact bounded algebra on fixed civil and abstract educational specimens.
No external expressions, symbolic code execution, or general theorem prover.
"""
import json
from fractions import Fraction as F
from itertools import combinations
from heuristica.engine import HeuristicaWorld
from nidus_ferox.engine import require, sha, branch_name

MODEL='formalis.fixed_equivalence.v1'
# dimensions: kg,m,s,A,K,mol,cd; temperature is a difference, not an affine Celsius value.
Z=(0,)*7; TIME=(0,0,1,0,0,0,0); TEMP=(0,0,0,0,1,0,0)
J=(1,2,-2,0,0,0,0); W=(1,2,-3,0,0,0,0); V=(1,2,-3,-1,0,0,0)
OHM=(1,2,-3,-2,0,0,0); FARAD=(-1,-2,4,2,0,0,0)
def dadd(a,b): return tuple(x+y for x,y in zip(a,b))
def dscale(a,n): return tuple(x*n for x in a)
def var(s): return ('v',s)
def num(n): return ('n',n)
def add(*a): return ('+',*a)
def mul(*a): return ('*',*a)
def power(a,n): return ('^',a,n)
def neg(a): return mul(num(-1),a)
def div(a,b): return mul(a,power(b,-1))
def prod(a,b):
    out={}
    for i,x in a.items():
        for j,y in b.items():
            m=dict(i)
            for k,v in j: m[k]=m.get(k,0)+v
            key=tuple(sorted((k,v) for k,v in m.items() if v)); out[key]=out.get(key,F(0))+x*y
    return {k:v for k,v in out.items() if v}
def canonical(expr,dimensions,positive):
    """Return exact Laurent polynomial and dimension; reject nonmonomial denominators.
    Caller uses only immutable built-in specimens; negative powers require nonzero factors.
    """
    op,*args=expr
    if op=='n': return ({():F(args[0])} if args[0] else {}),Z
    if op=='v': return {((args[0],1),):F(1)},dimensions[args[0]]
    if op=='+':
        vals=[canonical(x,dimensions,positive) for x in args]; d=vals[0][1]; require(all(q==d for _,q in vals),'incompatible sum dimensions')
        out={}
        for p,_ in vals:
            for k,v in p.items(): out[k]=out.get(k,F(0))+v
        return {k:v for k,v in out.items() if v},d
    if op=='*':
        p={():F(1)};d=Z
        for x in args:
            q,e=canonical(x,dimensions,positive);p=prod(p,q);d=dadd(d,e)
        return p,d
    if op=='^':
        p,d=canonical(args[0],dimensions,positive);n=args[1];require(type(n) is int and -4<=n<=4,'power outside domain')
        if n<0:
            require(len(p)==1,'denominator not a nonzero monomial');(m,c),=p.items();require(c!=0 and all(k in positive for k,_ in m),'nonzero denominator not established')
            return {tuple((k,e*n) for k,e in m):c**n},dscale(d,n)
        q={():F(1)}
        for _ in range(n):q=prod(q,p)
        return q,dscale(d,n)
    raise ValueError('unknown operator')
def substitute(e, mapping):
    op,*a=e
    if op=='v':return mapping.get(a[0],e)
    if op=='n':return e
    if op=='^':return power(substitute(a[0],mapping),a[1])
    return (op,*(substitute(x,mapping) for x in a))
def serial(p): return [{'monomial':[[s,e] for s,e in k],'coefficient':str(v)} for k,v in sorted(p.items())]

def specimens():
    t,c,g,u,r,cap,x,k,s,q,a,b=map(var,('T','C','G','U','R','Cap','X','k','S','q','a','b'))
    thermal={'T':TEMP,'C':dadd(J,dscale(TEMP,-1)),'G':dadd(W,dscale(TEMP,-1)),'S':TEMP,'q':W}
    rc={'U':V,'R':OHM,'Cap':FARAD,'S':V}
    abstract={'X':Z,'k':dscale(TIME,-1),'S':Z,'a':Z,'b':Z}
    # tau=t/time_scale, y=state/S; normalized rhs = time_scale/S * physical rhs.
    return {
      'thermal':(neg(div(mul(g,t),c)),thermal,{'C','G','S'},'T',div(c,g),'temperature difference'),
      'thermal_reordered':(mul(div(g,c),neg(t)),thermal,{'C','G','S'},'T',div(c,g),'temperature difference'),
      'rc':(neg(div(u,mul(r,cap))),rc,{'R','Cap','S'},'U',mul(r,cap),'voltage'),
      'abstract_decay':(neg(mul(k,x)),abstract,{'k','S'},'X',power(k,-1),'dimensionless population fraction'),
      'abstract_expanded':(add(neg(mul(num(2),k,x)),mul(k,x)),abstract,{'k','S'},'X',power(k,-1),'dimensionless population fraction'),
      'quadratic':(neg(mul(k,power(x,2))),abstract,{'k','S'},'X',power(k,-1),'dimensionless state; S fixed to 1'),
      'forced_thermal':(add(neg(div(mul(g,t),c)),div(q,c)),thermal,{'C','G','S'},'T',div(c,g),'temperature difference with heat input'),
      'invalid_units':(add(t,g),thermal,{'C','G','S'},'T',div(c,g),'intentional invalid negative control'),
      'unknown_denominator':(neg(div(mul(g,t),c)),thermal,{'G','S'},'T',div(c,g),'intentional missing nonzero assumption'),
    }

def analyze(name):
    e,d,pos,state,scale,meaning=specimens()[name]; d={**d,'y':Z}; y=var('y'); s=var('S')
    try:
        raw,dim=canonical(e,d,pos); require(dim==dadd(d[state],dscale(TIME,-1)),'rhs has wrong derivative dimension')
        _,sd=canonical(scale,d,pos);require(sd==TIME,'scale must be time')
        repl={state:mul(s,y)}
        if name=='quadratic': repl={state:y};s=num(1)
        transformed=mul(div(scale,s),substitute(e,repl));p,dim=canonical(transformed,d,pos)
        require(dim==Z,'normalized derivative not dimensionless')
        return {'name':name,'status':'NORMALIZED','meaning':meaning,'raw':serial(raw),'raw_dimension':list(dadd(d[state],dscale(TIME,-1))), 'canonical':serial(p),'normalization':{'state_symbol':state,'state_scale':1 if name=='quadratic' else 'S','time_scale_ast':json.loads(json.dumps(scale)),'physical_rhs_ast':json.loads(json.dumps(e))},'signature':sha(serial(p)), 'assumptions':sorted(pos),'dimension_order':['kg','m','s','A','K','mol','cd']}
    except ValueError as exc:
        return {'name':name,'status':'REJECTED','meaning':meaning,'reason':str(exc),'assumptions':sorted(pos)}

def run(parameters):
    require(isinstance(parameters,dict) and set(parameters)=={'suite'} and parameters['suite']=='fixed_civil_v1','invalid suite')
    rows=[analyze(n) for n in specimens()]; groups={}; pairs=[]
    for r in rows:
        if r['status']=='NORMALIZED': groups.setdefault(r['signature'],[]).append(r['name'])
    for a,b in combinations([r for r in rows if r['status']=='NORMALIZED'],2):
        pairs.append({'a':a['name'],'b':b['name'],'status':'EXACT_NORMALIZED_RHS_EQUAL' if a['canonical']==b['canonical'] else 'DIFFERENT_NORMALIZED_RHS'})
    return {'schema':'formalis.report.v1','model':MODEL,'parameters':dict(parameters),'physical_validation':False,'specimens':rows,'groups':groups,'pairs':pairs,'metrics':{'specimens':len(rows),'normalized':sum(r['status']=='NORMALIZED' for r in rows),'rejected':sum(r['status']=='REJECTED' for r in rows),'pairs':len(pairs),'equivalent_pairs':sum(p['status']=='EXACT_NORMALIZED_RHS_EQUAL' for p in pairs)},'residues':[{'kind':'FORMAL_REJECTION','specimen':r['name'],'reason':r['reason']} for r in rows if r['status']=='REJECTED']+[{'kind':'SCOPE','note':'Exact equality of normalized autonomous scalar RHS only; physical equivalence and general symbolic proof not established.'}]}

class FormalisWorld(HeuristicaWorld):
    def run_formalis(self,branch,expected,parameters):
        r=run(parameters); branch=branch_name(branch); slot='formalis:'+sha({'model':MODEL,'parameters':parameters})
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==r,'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_formalis(self):
        result=self.verify_heuristica();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('formalis:'):continue
                    r=self.get(c,rid);require(slot=='formalis:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'formalis_reports':len(seen),'formalis_replay':'PASS'}
