"""Offline civil low-temperature heat accounting; fixed-temperature ideal reservoirs."""
from fractions import Fraction
from cybernetica.engine import CyberWorld
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys
from synapse.engine import freeze
MODEL='energia.heat_recovery.v1'
POLICIES=('baseline','direct','storage')
SPEC={'model':MODEL,'scope':'idealized civil building low-temperature heat recovery, not equipment design','units':{'energy':'J','temperature':'K','time':'s'},'assumptions':['synthetic interval energy availability and demand','fixed-temperature heat reservoirs and ideal resistance heating','storage at demand temperature, integer per-step loss fraction, no charging rate or heat exchanger kinetics','all rejected heat ultimately equilibrates with reference environment','no external actuation'], 'physical_validation':False}

def integer(v,lo,hi):
    require(type(v) is int and lo<=v<=hi,'integer parameter out of bounds'); return v

def validate(p):
    keys(p,'policy step_seconds reference_K source_K demand_K capacity_J initial_J loss_permille recovery_limit_J electricity_limit_J source_J demand_J')
    require(p['policy'] in POLICIES,'policy')
    for k,lo,hi in [('step_seconds',1,3600),('reference_K',270,310),('source_K',270,370),('demand_K',280,350),('capacity_J',0,100000000),('initial_J',0,100000000),('loss_permille',0,1000),('recovery_limit_J',0,100000000),('electricity_limit_J',0,100000000)]: integer(p[k],lo,hi)
    require(p['reference_K']<p['demand_K'] and p['reference_K']<=p['source_K'],'temperature domain')
    require(p['initial_J']<=p['capacity_J'] and (p['policy']=='storage' or p['initial_J']==0),'initial storage')
    require(type(p['source_J']) is list and type(p['demand_J']) is list and 1<=len(p['source_J'])==len(p['demand_J'])<=720,'profile length')
    for v in p['source_J']+p['demand_J']: integer(v,0,100000000)
    return freeze(p)

def factor(T,T0): return Fraction(T-T0,T)
def ratio(x): return {'numerator':x.numerator,'denominator':x.denominator,'approx_J':float(x)}

def run(parameters):
    p=validate(parameters); S=p['initial_J']; rows=[]; f0=factor(p['source_K'],p['reference_K']); f1=factor(p['demand_K'],p['reference_K']); ex_total=Fraction(0)
    for i,(source,demand) in enumerate(zip(p['source_J'],p['demand_J'])):
        before=S; loss=S*p['loss_permille']//1000; S-=loss
        available=min(source,p['recovery_limit_J']) if p['policy']!='baseline' and p['source_K']>p['demand_K'] else 0
        direct=min(available,demand); remaining=demand-direct
        discharge=min(S,remaining) if p['policy']=='storage' else 0; S-=discharge; remaining-=discharge
        electric=min(remaining,p['electricity_limit_J']); unmet=remaining-electric
        charge=min(available-direct,p['capacity_J']-S) if p['policy']=='storage' else 0; S+=charge
        delivered=direct+discharge+electric; reject=source-direct-charge
        balance=source+electric+before-delivered-reject-loss-S
        # All rejection/loss ultimately reaches the reference environment. No claim about intermediate waste stream exergy.
        ex_destroy=source*f0+electric+before*f1-(delivered+S)*f1
        require(balance==0 and ex_destroy>=0 and 0<=S<=p['capacity_J'] and delivered+unmet==demand,'invariant failed')
        ex_total+=ex_destroy
        rows.append({'step':i+1,'time_s':(i+1)*p['step_seconds'],'source_J':source,'demand_J':demand,'direct_J':direct,'charge_J':charge,'discharge_J':discharge,'electric_J':electric,'delivered_J':delivered,'unmet_J':unmet,'rejected_J':reject,'storage_loss_J':loss,'storage_before_J':before,'storage_J':S,'balance_J':balance,'exergy_destroyed':ratio(ex_destroy)})
    totals={k:sum(r[k] for r in rows) for k in ('source_J','demand_J','direct_J','charge_J','discharge_J','electric_J','delivered_J','unmet_J','rejected_J','storage_loss_J')}
    totals['initial_storage_J']=p['initial_J']; totals['final_storage_J']=S; totals['balance_J']=totals['source_J']+totals['electric_J']+p['initial_J']-totals['delivered_J']-totals['rejected_J']-totals['storage_loss_J']-S
    totals['exergy_destroyed']=ratio(ex_total); totals['electric_kWh']=totals['electric_J']/3600000
    residues=[]
    for k in ('unmet_J','rejected_J','storage_loss_J'):
        if totals[k]: residues.append({'kind':k,'energy_J':totals[k]})
    return freeze({'schema':'energia.report.v1','spec':SPEC,'parameters':p,'history':rows,'metrics':totals,'check_passed':totals['balance_J']==0,'residues':residues,'physical_validations':0})

def compare(parameters):
    p=validate(parameters); require(p['initial_J']==0,'comparison requires empty initial storage')
    return {'schema':'energia.comparison.v1','reports':{x:run({**p,'policy':x}) for x in POLICIES}}

class EnergiaWorld(CyberWorld):
    def run_energia(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='energia:'+sha({'model':MODEL,'parameters':p}); cost=len(p['source_J'])
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'energia replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_energia(self):
        result=self.verify_cyber(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('energia:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='energia:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'energia replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'energia residue missing')
                    ids.add(rid)
        return {**result,'energia_reports':len(ids),'energia_replay':'PASS'}
