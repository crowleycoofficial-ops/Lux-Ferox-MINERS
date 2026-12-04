"""Offline civil low-temperature heat cascade; no equipment design or actuation."""
import math
from organum import engine as organum
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import keys, require
from synapse.engine import freeze
from energia.engine import integer

MODEL='symbiosis.civil_heat_cascade.v1'
POLICIES=('baseline','direct','storage')

def validate(p):
    keys(p,'organum collection_permille')
    q=organum.validate(p['organum']); t=q['thermal']; h=q['material']['heat']
    require(type(t['step_seconds']) is int and t['steps']*t['step_seconds']==2*h['step_seconds'] and h['step_seconds']%t['step_seconds']==0,'unaligned physical clocks')
    require(h['source_J']==[0,0],'source must be derived, not supplied')
    require(h['source_K']>h['demand_K'],'heat cascade temperature ordering')
    require(type(p['collection_permille']) is list and len(p['collection_permille'])==2,'collection profile')
    for x in p['collection_permille']: integer(x,0,1000)
    return freeze(p)

def collection(p,t):
    q=p['organum']; h=q['material']['heat']; th=q['thermal']; n=h['step_seconds']//th['step_seconds']; out=[]
    require(t['schema']=='cybernetica.report.v1' and t['parameters']==th and t['check_passed'] is True,'thermal provenance')
    require(len(t['history'])==th['steps'],'thermal history size')
    for i,rate in enumerate(p['collection_permille']):
        rows=t['history'][i*n:(i+1)*n]; signed=math.fsum(r['loss_J'] for r in rows)
        # Only outward heat, with the assumed collector temperature between both endpoint interior temperatures and ambient.
        eligible=math.fsum(max(0.,r['loss_J']) for r in rows if min(r['before_C'],r['temperature_C'])+273.15>=h['source_K']>r['ambient_C']+273.15)
        # Round down in joules. This is a declared available fraction, not exchanger performance.
        offered=math.floor(eligible*rate/1000)
        require(0<=offered<=eligible,'collection limit')
        out.append({'start_s':i*h['step_seconds'],'end_s':(i+1)*h['step_seconds'],'signed_greenhouse_loss_J':signed,'eligible_outward_J':eligible,'offered_J':offered,'remaining_signed_exchange_J':signed-offered})
    return out

def assemble(parameters,t):
    p=validate(parameters); q=p['organum']; windows=collection(p,t); offered=[r['offered_J'] for r in windows]
    material={**q['material'],'heat':{**q['material']['heat'],'source_J':offered}}
    effective={**q,'material':material}; m=organum.matter.run(material); base,nodes=organum._assemble(effective,t,m)
    heat=m['heat_report']; hm=heat['metrics']; tm=t['metrics']; mm=m['metrics']; e=base['flux']['energy']; rows=[]
    for w,h in zip(windows,heat['history']):
        require(w['end_s']==h['time_s'] and w['offered_J']==h['source_J'],'port mismatch')
        rows.append({**w,'direct_J':h['direct_J'],'charge_J':h['charge_J'],'discharge_J':h['discharge_J'],'auxiliary_electric_J':h['electric_J'],'delivered_J':h['delivered_J'],'rejected_J':h['rejected_J'],'storage_loss_J':h['storage_loss_J'],'store_J':h['storage_J'],'unmet_J':h['unmet_J'],'port_balance_J':h['balance_J']})
    # The collector substitutes part of the prescribed greenhouse boundary exchange. No thermal feedback is claimed.
    delta=q['thermal']['capacity']*(tm['final_C']-q['thermal']['initial']); remaining=math.fsum(w['remaining_signed_exchange_J'] for w in windows)
    thermal_in=tm['input_J']+hm['electric_J']; thermal_out=delta+remaining+hm['delivered_J']+hm['rejected_J']+hm['storage_loss_J']+hm['final_storage_J']
    residual=thermal_in-thermal_out
    require(abs(residual)<=1e-8*max(1.,abs(thermal_in),abs(thermal_out)),'global thermal energy balance')
    require(hm['source_J']==sum(offered) and hm['balance_J']==0,'exact heat port balance')
    refs={**base['nodes'],'organum':sha(base)}; nodes={**nodes,'organum':base}
    residues=list(base['residues'])
    if hm['final_storage_J']: residues.append({'node':'symbiosis','item':{'kind':'stored_heat_remaining','energy_J':hm['final_storage_J']},'stock_accounting':'reference_only'})
    r={'schema':'symbiosis.report.v1','model':MODEL,'parameters':p,'nodes':refs,'edges':[{'source':'thermal','target':'energy','kind':'bounded_low_temperature_heat_port','unit':'J','source_K':material['heat']['source_K'],'demand_K':material['heat']['demand_K'],'window_seconds':material['heat']['step_seconds']},*base['edges']], 'windows':rows,'flux':base['flux'],'metrics':{'offered_J':sum(offered),'recovered_J':hm['direct_J']+hm['discharge_J'],'auxiliary_electric_J':hm['electric_J'],'total_electric_J':e['total_electric'],'sorting_electric_J':mm['sorting_electric_J'],'remaining_signed_greenhouse_exchange_J':remaining,'greenhouse_delta_J':delta,'thermal_balance_J':residual,'auxiliary_balance_J':hm['balance_J'],'unmet_J':hm['unmet_J'],'final_storage_J':hm['final_storage_J'],'correct_g':mm['correct_g']},'plan_resource_feasible':base['plan_resource_feasible'],'check_passed':True,'residues':residues,'physical_validations':0,'scope':'offline idealized civil heat cascade; fixed prescribed greenhouse exchange; low-temperature auxiliary service is synthetic; intra-window availability idealized, no exchanger design, feedback or actual actuation; sorting electricity excluded from thermal balance but included in total electricity'}
    return freeze(r),nodes

def run(parameters,cache):
    p=validate(parameters); q=p['organum']; c=organum.compute
    receipt=c.run({'jobs':[q['thermal'] for _ in q['codecs']],'workers':1},'cached_sequential',cache)
    t=cache.get(c.key(q['thermal'],receipt['fingerprint']),q['thermal'])
    require(t is not None and all(x==sha(t) for x in receipt['result_sha256']),'cache provenance')
    r,nodes=assemble(p,t)
    return {'report':r,'objects':nodes,'compute_receipt':receipt}

class SymbiosisWorld(organum.OrganumWorld):
    def run_symbiosis(self,branch,expected,parameters,cache):
        p=validate(parameters); branch=branch_name(branch); slot='symbiosis:'+sha({'model':MODEL,'parameters':p}); q=p['organum']; cost=q['thermal']['steps']+2+len(q['codecs'])
        with self.conn() as c:
            s=self.state(c,expected); require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; r=self.get(c,rid); require(r['parameters']==p,'parameter mismatch'); self._verify_sym(c,s,rid,r,False,{})
                return {'head':expected,'report':rid,'reused':True,'cost_units':0,'compute_receipt':None}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        b=run(p,cache); r=b['report']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed')
            for k,v in b['objects'].items(): require(self.put(c,v)==r['nodes'][k],'node hash mismatch')
            rid=self.put(c,r); s['entities'][slot]=rid
            for item in r['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost,'compute_receipt':b['compute_receipt']}
    def _verify_sym(self,c,s,rid,r,deep,memo):
        p=validate(r['parameters']); nodes={k:self.get(c,v) for k,v in r['nodes'].items()}; t=nodes['thermal']
        if deep:
            k=sha(p['organum']['thermal'])
            if k not in memo: memo[k]=organum.thermal.run(p['organum']['thermal'])
            require(t==memo[k],'thermal replay mismatch')
        rr,nn=assemble(p,t); require(rr==r and nn==nodes,'symbiosis replay mismatch')
        for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
    def verify_symbiosis(self):
        result=self.verify_organum(); seen=set(); memo={}
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('symbiosis:'): continue
                    r=self.get(c,rid); require(slot=='symbiosis:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch'); self._verify_sym(c,s,rid,r,rid not in seen,memo); seen.add(rid)
        return {**result,'symbiosis_reports':len(seen),'symbiosis_replay':'PASS','symbiosis_distinct_thermal_replays':len(memo)}
