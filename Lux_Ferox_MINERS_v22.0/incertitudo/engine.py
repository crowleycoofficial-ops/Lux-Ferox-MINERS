"""Uncertainty propagation for a fixed, passive, lumped thermal specimen.
No external data, hardware, arbitrary models or network access.
"""
import math
import random
import statistics
from fractions import Fraction
from cybernetica.engine import transition
from multiscala.engine import MultiscalaWorld
from nidus_ferox.engine import require, sha, branch_name

MODEL = 'incertitudo.cooling.v1'
MODES = ('independent', 'same_rank', 'opposite_rank')
COUNTS = (256, 1024, 4096)
C_RANGE = (108000, 132000)  # J/K
G_RANGE = (72, 88)  # W/K
C0, G0 = 120000, 80
T0, AMBIENT, DURATION = 313, 293, 1800
REFINEMENTS = (8, 32, 128, 512, 2048)


def validate(p):
    require(isinstance(p, dict) and set(p) == {'dependence', 'samples', 'seed'}, 'invalid parameters')
    require(isinstance(p['dependence'], str) and p['dependence'] in MODES, 'invalid dependence')
    require(type(p['samples']) is int and p['samples'] in COUNTS, 'invalid sample count')
    require(type(p['seed']) is int and 0 <= p['seed'] <= 2**32-1, 'invalid seed')
    return dict(p)


def exact_excess(c, g):
    return (T0-AMBIENT)*math.exp(-DURATION*g/c)


def ratio_bounds():
    return Fraction(G_RANGE[0], C_RANGE[1]), Fraction(G_RANGE[1], C_RANGE[0])


def fraction_pair(v):
    return [v.numerator, v.denominator]


def bounds():
    lo, hi = ratio_bounds()
    return {'rate_per_s_exact': [fraction_pair(lo), fraction_pair(hi)],
            'tau_s_exact': [fraction_pair(1/hi), fraction_pair(1/lo)],
            'initial_heat_flow_W_exact': [G_RANGE[0]*(T0-AMBIENT), G_RANGE[1]*(T0-AMBIENT)],
            'final_excess_K': [(T0-AMBIENT)*math.exp(-DURATION*float(hi)), (T0-AMBIENT)*math.exp(-DURATION*float(lo))],
            'note': 'Monotone rectangular support; exponential evaluated in floating point, not outward-rounded interval arithmetic.'}


def quantile(values, q):
    require(len(values)>0 and 0<=q<=1, 'invalid quantile')
    s=sorted(values); j=(len(s)-1)*q; a=math.floor(j); b=math.ceil(j)
    return s[a]+(j-a)*(s[b]-s[a])


def sample_inputs(p):
    p=validate(p); r=random.Random(p['seed'])
    for _ in range(p['samples']):
        u,v=r.random(),r.random()
        if p['dependence']=='same_rank': v=u
        elif p['dependence']=='opposite_rank': v=1-u
        yield C_RANGE[0]+u*(C_RANGE[1]-C_RANGE[0]), G_RANGE[0]+v*(G_RANGE[1]-G_RANGE[0])


def refinement():
    target=exact_excess(C0,G0); result=[]
    for n in REFINEMENTS:
        x=float(T0-AMBIENT); a=DURATION*G0/(C0*n)
        for _ in range(n): x-=a*x
        result.append({'steps':n,'step_s':DURATION/n,'final_excess_K':x,'absolute_error_K':abs(x-target)})
    return result


def run(parameters):
    p=validate(parameters); b=bounds(); low,high=b['final_excess_K']; observations=[]
    max_check=max_balance=0.0
    for c,g in sample_inputs(p):
        end,loss,balance=transition(T0,AMBIENT,0,c,g,DURATION)
        x=end-AMBIENT; ref=exact_excess(c,g)
        max_check=max(max_check,abs(x-ref)); max_balance=max(max_balance,abs(balance))
        require(low-1e-10<=x<=high+1e-10,'support violation')
        require(abs(x-ref)<1e-10 and abs(balance)<1e-7,'thermal cross-check failed')
        observations.append({'capacity_J_K':c,'conductance_W_K':g,'final_excess_K':x,'heat_released_J':loss})
    x=[a['final_excess_K'] for a in observations]; nominal=exact_excess(C0,G0)
    # First-order local sensitivities, with signs retained. Not global variance indices.
    sens_c=nominal*DURATION*G0/(C0*C0); sens_g=-nominal*DURATION/C0
    # Same marginals do not imply the same joint distribution.
    r=refinement(); width=high-low
    spread=quantile(x,.95)-quantile(x,.05)
    residues=[{'kind':'PARAMETER_SUPPORT_UNCALIBRATED','note':'Synthetic input intervals and dependence; no measured probability law.'},
              {'kind':'NUMERICAL_REFINEMENT','note':'Nominal numerical error is distinct from propagated input spread. No automatic stopping or conclusion filtering.'}]
    return {'schema':'incertitudo.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
            'spec':{'capacity_J_K':list(C_RANGE),'conductance_W_K':list(G_RANGE),'initial_K':T0,'ambient_K':AMBIENT,'duration_s':DURATION,'marginals':'uniform synthetic','dependence':p['dependence'],'source':'cybernetica.engine.transition, zero input, independent closed-form comparison'},
            'bounds':b,'observations':observations,'refinement':r,'residues':residues,
            'metrics':{'nominal_excess_K':nominal,'rectangular_support_width_K':width,'mean_K':statistics.fmean(x),'sample_sd_K':statistics.stdev(x),'q05_K':quantile(x,.05),'q50_K':quantile(x,.5),'q95_K':quantile(x,.95),'central_90pct_sample_width_K':spread,'mean_sampling_se_independent_draws_K':statistics.stdev(x)/math.sqrt(len(x)), 'max_crosscheck_K':max_check,'max_balance_J':max_balance,'local_dT_dC_K_per_J_K':sens_c,'local_dT_dG_K_per_W_K':sens_g,'dimensionless_elasticity_C':sens_c*C0/nominal,'dimensionless_elasticity_G':sens_g*G0/nominal,'samples':len(x),'euler_steps_total':sum(REFINEMENTS)}}


class IncertitudoWorld(MultiscalaWorld):
    def run_incertitudo(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='incertitudo:'+sha({'model':MODEL,'parameters':p})
        cost=p['samples']+sum(REFINEMENTS) # logical accounting only; verification not included
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'report mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
            report=run(p); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1
            head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':cost}

    def verify_incertitudo(self):
        result=self.verify_multiscala(); seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('incertitudo:'): continue
                    r=self.get(c,rid); p=validate(r['parameters'])
                    require(slot=='incertitudo:'+sha({'model':MODEL,'parameters':p}),'slot mismatch')
                    if rid not in seen: require(r==run(p),'report replay mismatch'); seen.add(rid)
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'incertitudo_reports':len(seen),'incertitudo_replay':'PASS'}
