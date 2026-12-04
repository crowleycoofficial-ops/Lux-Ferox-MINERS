"""Fixed offline two-cell passive thermal composition; exact discrete balances."""
from fractions import Fraction as F
from analogia.engine import AnalogiaWorld, prediction
from formalis.engine import analyze
from nidus_ferox.engine import require, sha, branch_name

MODEL='synthesis.passive_cells.v1'
P={'suite':'fixed_passive_v1'}
C=(F(2),F(3))
STEPS=24
CASES={'isolated':(F(0),F(0)), 'coupled':(F(1,4),F(0)),
       'ambient':(F(0),F(1,8)), 'composite':(F(1,4),F(1,8))}
PROFILES={'gradient':(F(20),F(0)), 'uniform':(F(8),F(8))}
PORT={'quantity':'heat_energy','unit':'J','step_s':1,'reference':'ambient_293K'}


def validate(p):
    require(isinstance(p,dict) and p==P,'invalid fixed suite')
    return dict(p)


def compatible(source, sink):
    """Fixed contract; checks declared fields, not physical feasibility."""
    return (isinstance(source,dict) and isinstance(sink,dict)
            and source=={**PORT,'direction':'out'} and sink=={**PORT,'direction':'in'}
            and type(source['step_s']) is int and type(sink['step_s']) is int)


def interfaces():
    source={**PORT,'direction':'out'}; sink={**PORT,'direction':'in'}
    cases={'matching':sink,'wrong_unit':{**sink,'unit':'W'},
           'wrong_clock':{**sink,'step_s':2}, 'wrong_direction':{**sink,'direction':'out'},
           'wrong_reference':{**sink,'reference':'other'}}
    return [{'case':k,'source':source,'sink':v,'compatible':compatible(source,v)} for k,v in cases.items()]


def modes(initial,g,a,t):
    """Independent exact solution of the same discrete update via weighted mean and gap."""
    mean=sum(c*y for c,y in zip(C,initial))/sum(C)
    gap=initial[0]-initial[1]
    m=mean*(1-a)**t
    d=gap*(1-a-g*sum(1/c for c in C))**t
    return (m+C[1]/sum(C)*d,m-C[0]/sum(C)*d)


def simulate(case,profile):
    require(isinstance(case,str) and case in CASES,'unknown fixed case')
    require(isinstance(profile,str) and profile in PROFILES,'unknown fixed profile')
    g,a=CASES[case]; initial=PROFILES[profile]; y=initial
    e0=sum(c*v for c,v in zip(C,y)); rejected=F(0); hist=[]
    for t in range(STEPS+1):
        e=sum(c*v for c,v in zip(C,y)); require(e+rejected==e0,'energy balance')
        require(y==modes(initial,g,a,t),'mode check mismatch')
        require(all(0<=v<=max(initial) for v in y),'maximum principle')
        row={'step':t,'excess_K':[str(v) for v in y],'energy_J':str(e),
             'ambient_cumulative_J':str(rejected),'global_residual_J':'0'}
        if t<STEPS:
            # Both fluxes evaluated on the same old state; signed heat A -> B.
            q=g*(y[0]-y[1]); losses=tuple(a*c*v for c,v in zip(C,y))
            delta=(-q-losses[0],q-losses[1]); nxt=tuple(v+d/c for v,d,c in zip(y,delta,C))
            require(all(c*(b-v)==d for c,b,v,d in zip(C,nxt,y,delta)),'local balance')
            row.update(exchange_A_to_B_J=str(q),ambient_step_J=[str(v) for v in losses],local_residual_J=['0','0'])
            rejected+=sum(losses); y=nxt
        hist.append(row)
    # The continuous counterpart is two independent scalar decay modes. Reuse ANALOGIA's
    # actual closed-form evaluation, with positive rate and unit time; no arbitrary solver.
    rates=(a,a+g*sum(1/c for c in C))
    mean0=e0/sum(C); gap0=initial[0]-initial[1]
    factors=[prediction('closed_form',1,r*STEPS,1)['ratio'] if r else 1.0 for r in rates]
    m=float(mean0)*factors[0]; d=float(gap0)*factors[1]
    continuous=[m+float(C[1]/sum(C))*d,m-float(C[0]/sum(C))*d]
    return {'case':case,'profile':profile,'conductance_W_per_K':str(g),'ambient_rate_per_s':str(a),
            'mode_rates_per_s':[str(r) for r in rates], 'discrete_mode_factors':[str(1-r) for r in rates],
            'history':hist,'metrics':{'initial_energy_J':str(e0),'final_energy_J':float(F(hist[-1]['energy_J'])),
            'ambient_energy_J':float(rejected),'final_excess_K':[float(v) for v in y],
            'final_gap_K':float(abs(y[0]-y[1])),'exact_discrete_mode_check':True,
            'continuous_final_excess_K':continuous,'max_discretization_error_K':max(abs(float(v)-r) for v,r in zip(y,continuous)),
            'global_residual_J':0,'max_local_residual_J':0}}


def run(parameters):
    p=validate(parameters); ports=interfaces(); require(ports[0]['compatible'],'interface mismatch')
    formal=analyze('thermal'); require(formal['status']=='NORMALIZED','formal reference unavailable')
    rows=[simulate(case,profile) for case in CASES for profile in PROFILES]
    return {'schema':'synthesis.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
            'capacities_J_per_K':[str(v) for v in C],'step_s':1,'steps':STEPS,
            'formal_thermal_sha256':sha(formal),'mode_method':'analogia.prediction/heuristica.closed_form',
            'interfaces':ports,'experiments':rows,'metrics':{'experiments':len(rows),'transitions':len(rows)*STEPS,
            'rejected_interfaces':sum(not r['compatible'] for r in ports),'exact_mode_checks':len(rows)*(STEPS+1)},
            'residues':[{'kind':'INTERFACE_MISMATCH','case':r['case'],'source':r['source'],'sink':r['sink']} for r in ports if not r['compatible']]+
            [{'kind':'DISCRETIZATION_ERROR','case':r['case'],'profile':r['profile'],'max_error_K':r['metrics']['max_discretization_error_K']} for r in rows if r['metrics']['max_discretization_error_K']>0]+
            [{'kind':'SCOPE','note':'Fixed two-cell passive synthetic model, same ambient, proportional ambient rates, no automatic composition or physical validation. Exact balances are discrete only.'}]}


class SynthesisWorld(AnalogiaWorld):
    def run_synthesis(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='synthesis:'+sha({'model':MODEL,'parameters':p})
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

    def verify_synthesis(self):
        result=self.verify_analogia();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('synthesis:'):continue
                    r=self.get(c,rid);require(slot=='synthesis:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'synthesis_reports':len(seen),'synthesis_replay':'PASS'}
