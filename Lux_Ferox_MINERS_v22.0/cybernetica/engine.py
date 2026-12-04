"""Bounded offline greenhouse heating benchmark; no hardware interface."""
import math
from autonomia_collectiva.engine import CollectivaWorld
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys, real
from synapse.engine import freeze
MODEL='cybernetica.greenhouse.v1'
POLICIES=('constant','thermostat','proportional','pi')
SPEC={'model':MODEL,'scope':'single well-mixed civil greenhouse, synthetic parameters, heating only', 'units':{'temperature':'degC','capacity':'J/K','conductance':'W/K','power':'W','time':'s','energy':'J'},'assumptions':['constant thermal capacity and conductance','zero-order hold on ambient and heating per sample','no solar gains, humidity, spatial gradients or hardware'], 'physical_validation':False}

def validate(p):
    keys(p,'policy capacity conductance power_limit target initial ambient cold_ambient step_seconds steps shock_start shock_end')
    require(p['policy'] in POLICIES,'policy')
    for k,lo,hi in [('capacity',10000,1e7),('conductance',1,500),('power_limit',1,5000),('target',10,25),('initial',0,35),('ambient',0,30),('cold_ambient',0,30),('step_seconds',1,600)]: real(p[k],lo,hi)
    require(type(p['steps']) is int and 1<=p['steps']<=720,'steps')
    require(type(p['shock_start']) is int and type(p['shock_end']) is int and 0<=p['shock_start']<=p['shock_end']<=p['steps'],'shock window')
    return freeze(p)

def transition(T,Ta,u,C,G,dt):
    # Exact evolution over one held interval, plus analytic interval integral of heat loss.
    eq=Ta+u/G; r=-math.expm1(-G*dt/C); end=T+(eq-T)*r
    avg=eq+(T-eq)*r/(G*dt/C)
    loss=G*(avg-Ta)*dt
    return end,loss,C*(end-T)-u*dt+loss

def run(parameters):
    p=validate(parameters); C,G,limit,dt=(p[k] for k in ('capacity','conductance','power_limit','step_seconds')); target=p['target']; T=p['initial']; integ=0.; active=False; rows=[]; previous=0.; changes=0
    for i in range(p['steps']):
        Ta=p['cold_ambient'] if p['shock_start']<=i<p['shock_end'] else p['ambient']; error=target-T; base=G*max(0,target-p['ambient']); raw=0.
        if p['policy']=='constant': raw=base
        elif p['policy']=='thermostat':
            if T<target-.5: active=True
            elif T>target+.5: active=False
            raw=limit if active else 0.
        elif p['policy']=='proportional': raw=base+2*G*error
        else:
            candidate=integ+error*dt; raw=base+2*G*error+(G*G/C)*candidate
            # Conditional integration prevents integral accumulation into saturation.
            if (raw>limit and error>0) or (raw<0 and error<0): raw=base+2*G*error+(G*G/C)*integ
            else: integ=candidate
        u=max(0.,min(limit,raw)); end,loss,res=transition(T,Ta,u,C,G,dt)
        require(all(math.isfinite(x) for x in (end,loss,res,u)),'nonfinite result')
        changes+=int(abs(u-previous)>1e-9); previous=u
        rows.append({'step':i+1,'time_s':(i+1)*dt,'ambient_C':Ta,'before_C':T,'temperature_C':end,'power_W':u,'input_J':u*dt,'loss_J':loss,'balance_J':res,'saturated':raw<0 or raw>limit}); T=end
    maxres=max(abs(r['balance_J']) for r in rows); total_input=sum(r['input_J'] for r in rows); total_loss=sum(r['loss_J'] for r in rows); total_res=C*(T-p['initial'])-total_input+total_loss
    # Endpoint tracking metrics; not continuous comfort duration.
    metrics={'mean_abs_error_K':sum(abs(r['temperature_C']-target) for r in rows)/len(rows),'max_abs_error_K':max(abs(r['temperature_C']-target) for r in rows),'within_1K_samples':sum(abs(r['temperature_C']-target)<=1 for r in rows),'input_J':total_input,'input_kWh':total_input/3.6e6,'loss_J':total_loss,'max_balance_J':maxres,'total_balance_J':total_res,'power_changes':changes,'saturated_samples':sum(r['saturated'] for r in rows),'final_C':T,'samples':len(rows)}
    passed=maxres<=1e-7*max(1,total_input,abs(total_loss)) and abs(total_res)<=1e-7*max(1,total_input,abs(total_loss))
    residues=[]
    if not passed: residues.append({'kind':'energy_balance_divergence'})
    if metrics['within_1K_samples']<len(rows): residues.append({'kind':'tracking_outside_band','samples':len(rows)-metrics['within_1K_samples']})
    return freeze({'schema':'cybernetica.report.v1','spec':SPEC,'parameters':p,'history':rows,'metrics':metrics,'check_passed':passed,'residues':residues,'physical_validations':0})

def compare(parameters):
    p=validate(parameters); return {'schema':'cybernetica.comparison.v1','reports':{x:run({**p,'policy':x}) for x in POLICIES},'scope':'same synthetic plant and disturbance; no general ranking'}

class CyberWorld(CollectivaWorld):
    def run_cyber(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='cybernetica:'+sha({'model':MODEL,'parameters':p}); cost=p['steps']
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'cybernetica replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_cyber(self):
        result=self.verify_collectiva(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('cybernetica:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='cybernetica:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'cybernetica replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'cybernetica residue missing')
                    ids.add(rid)
        return {**result,'cyber_reports':len(ids),'cyber_replay':'PASS'}
