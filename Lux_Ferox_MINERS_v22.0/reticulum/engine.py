"""Bounded offline educational heat network for two civil service loads.
Not a general network optimizer, equipment sizing tool or controller.
"""
from symbiosis import engine as sym
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import keys, require
from synapse.engine import freeze

MODEL='reticulum.civil_heat_network.v1'
TOPOLOGIES=('isolated','direct','buffered')
SCENARIOS=('normal','buffer_outage','limited_backup')
# Fixed synthetic assumptions, in SI units. No physical equipment parameters.
CAPACITY_J=30000
LOSS_PERMILLE=20
TRANSFER_LOSS_PERMILLE=50
SECOND_LOAD_J=(12000,18000)
SECOND_LOAD_K=280

def validate(p):
    keys(p,'symbiosis topology scenario')
    q=sym.validate(p['symbiosis'])
    h=q['organum']['material']['heat']
    require(h['policy']=='baseline','use independent source report')
    require(h['step_seconds']==3600,'fixed hourly benchmark')
    require(h['initial_J']==0 and h['reference_K']<SECOND_LOAD_K<h['source_K'],'temperature or initial stock incompatible')
    require(p['topology'] in TOPOLOGIES and p['scenario'] in SCENARIOS,'unsupported benchmark variant')
    return freeze(p)

def network(p,source,heat):
    """Fixed five-node energy ledger; explicit boundary transfers and storage."""
    h=p['symbiosis']['organum']['material']['heat']; store=0; rows=[]
    nodes=('collector','bus','buffer','service_a','service_b')
    for i,(w,d) in enumerate(zip(source['windows'],heat['history'])):
        require(w['end_s']==d['time_s'],'clock mismatch')
        require(d['demand_J']>=0 and type(d['demand_J']) is int,'invalid demand')
        demand={'service_a':d['demand_J'],'service_b':SECOND_LOAD_J[i]}
        eligible={'service_a':h['source_K']>h['demand_K'],'service_b':h['source_K']>SECOND_LOAD_K}
        offered=w['offered_J']; before=store; edges=[]
        def flow(a,b,v,kind='heat'):
            require(type(v) is int and v>=0,'invalid flow')
            if v: edges.append({'source':a,'target':b,'J':v,'kind':kind})
        flow('boundary','collector',offered)
        transfer=offered if p['topology']!='isolated' else 0
        loss=transfer*TRANSFER_LOSS_PERMILLE//1000
        flow('collector','ambient',offered-transfer+loss)
        flow('collector','bus',transfer-loss)
        available=transfer-loss
        buffered=p['topology']=='buffered'
        online=buffered and not(p['scenario']=='buffer_outage' and i==1)
        storage_loss=store*LOSS_PERMILLE//1000
        store-=storage_loss; flow('buffer','ambient',storage_loss)
        direct={}; discharge={}; backup={}; unmet={}; backup_left=min(10000,h['electricity_limit_J']) if p['scenario']=='limited_backup' else h['electricity_limit_J']
        # Deliberately fixed service order, not an optimized dispatcher.
        for n in demand:
            direct[n]=min(demand[n],available) if eligible[n] else 0
            available-=direct[n]; flow('bus',n,direct[n])
            discharge[n]=min(store,demand[n]-direct[n]) if online and eligible[n] else 0
            store-=discharge[n]; flow('buffer',n,discharge[n])
            backup[n]=min(backup_left,demand[n]-direct[n]-discharge[n]); backup_left-=backup[n]
            flow('electric_boundary',n,backup[n],'ideal_resistive_conversion')
            delivered=direct[n]+discharge[n]+backup[n]; unmet[n]=demand[n]-delivered
            flow(n,'useful_heat',delivered)
        charge=min(available,CAPACITY_J-store) if online else 0
        store+=charge; available-=charge; flow('bus','buffer',charge); flow('bus','ambient',available)
        balances={n:sum(e['J'] for e in edges if e['target']==n)-sum(e['J'] for e in edges if e['source']==n)-(store-before if n=='buffer' else 0) for n in nodes}
        require(all(v==0 for v in balances.values()) and 0<=store<=CAPACITY_J,'node balance')
        residual=offered+sum(backup.values())+before-sum(demand[n]-unmet[n] for n in demand)-sum(e['J'] for e in edges if e['target']=='ambient')-store
        require(residual==0,'boundary balance')
        rows.append({'start_s':w['start_s'],'end_s':w['end_s'],'offered_J':offered,'demand_J':demand,'direct_J':direct,'discharge_J':discharge,'backup_J':backup,'unmet_J':unmet,'charge_J':charge,'storage_loss_J':storage_loss,'transfer_loss_J':loss,'store_J':store,'buffer_online':online,'edges':edges,'node_balance_J':balances,'boundary_balance_J':residual})
    totals={k:sum(sum(r[k].values()) for r in rows) for k in ('demand_J','direct_J','discharge_J','backup_J','unmet_J')}
    totals.update(offered_J=sum(r['offered_J'] for r in rows),ambient_J=sum(e['J'] for r in rows for e in r['edges'] if e['target']=='ambient'),final_store_J=store,transfer_loss_J=sum(r['transfer_loss_J'] for r in rows),storage_loss_J=sum(r['storage_loss_J'] for r in rows),boundary_balance_J=0)
    totals['recovered_J']=totals['direct_J']+totals['discharge_J']; totals['delivered_J']=totals['demand_J']-totals['unmet_J']
    require(totals['offered_J']+totals['backup_J']==totals['delivered_J']+totals['ambient_J']+store,'global balance')
    return rows,totals

def assemble(p,thermal):
    p=validate(p); source,nodes=sym.assemble(p['symbiosis'],thermal)
    heat=nodes['energy']; rows,metrics=network(p,source,heat)
    metrics['total_electric_J']=source['metrics']['total_electric_J']-source['metrics']['auxiliary_electric_J']+metrics['backup_J']
    budget=p['symbiosis']['organum']['electric_budget_J']
    metrics['global_thermal_balance_J']=thermal['metrics']['input_J']+metrics['backup_J']-(source['metrics']['greenhouse_delta_J']+source['metrics']['remaining_signed_greenhouse_exchange_J']+metrics['delivered_J']+metrics['ambient_J']+metrics['final_store_J'])
    require(abs(metrics['global_thermal_balance_J'])<=1e-6,'global thermal balance')
    material_ok=nodes['material']['metrics']['planned_passes']>0 and not any(x['status']=='BUDGET_INSUFFICIENT' for x in nodes['material']['history'])
    refs={**source['nodes'],'symbiosis':sha(source)}; nodes={**nodes,'symbiosis':source}
    residues=[{'kind':'remaining_buffer_heat','J':metrics['final_store_J']},{'kind':'unserved_demand','J':metrics['unmet_J']},{'kind':'ambient_exchange_not_available_as_stock','J':metrics['ambient_J']}]
    r={'schema':'reticulum.report.v1','model':MODEL,'parameters':p,'nodes':refs,'windows':rows,'assumptions':{'buffer_capacity_J':CAPACITY_J,'buffer_temperature_K':p['symbiosis']['organum']['material']['heat']['demand_K'],'buffer_loss_permille':LOSS_PERMILLE,'transfer_loss_permille':TRANSFER_LOSS_PERMILLE,'second_load_K':SECOND_LOAD_K,'second_load_J':list(SECOND_LOAD_J),'fixed_service_order':['service_a','service_b']},'metrics':metrics,'resource_feasible':metrics['unmet_J']==0 and metrics['total_electric_J']<=budget and material_ok,'residues':residues,'check_passed':True,'physical_validations':0,'scope':'fixed offline educational network; boundary heat prescribed; ideal heat delivery and backup; fictitious second load and transfer losses; no physical feedback, equipment sizing, automated topology generation or control'}
    return freeze(r),nodes

def run(p,cache):
    p=validate(p); q=p['symbiosis']['organum']; c=sym.organum.compute
    receipt=c.run({'jobs':[q['thermal']],'workers':1},'cached_sequential',cache)
    t=cache.get(c.key(q['thermal'],receipt['fingerprint']),q['thermal']); require(t is not None and receipt['result_sha256']==[sha(t)],'cache provenance')
    r,nodes=assemble(p,t); return {'report':r,'objects':nodes,'compute_receipt':receipt}

class ReticulumWorld(sym.SymbiosisWorld):
    def run_reticulum(self,branch,expected,parameters,cache):
        p=validate(parameters); branch=branch_name(branch); slot='reticulum:'+sha({'model':MODEL,'parameters':p}); cost=p['symbiosis']['organum']['thermal']['steps']+2
        with self.conn() as c:
            s=self.state(c,expected); require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; r=self.get(c,rid); require(r['parameters']==p,'parameter mismatch'); self._verify_ret(c,s,rid,r,False,{})
                return {'head':expected,'report':rid,'reused':True,'compute_receipt':None}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        b=run(p,cache); r=b['report']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed')
            for k,v in b['objects'].items(): require(self.put(c,v)==r['nodes'][k],'node hash mismatch')
            rid=self.put(c,r); s['entities'][slot]=rid
            for item in r['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'compute_receipt':b['compute_receipt']}
    def _verify_ret(self,c,s,rid,r,deep,memo):
        p=validate(r['parameters']); nodes={k:self.get(c,v) for k,v in r['nodes'].items()}; t=nodes['thermal']
        if deep:
            q=p['symbiosis']['organum']['thermal']; k=sha(q)
            if k not in memo: memo[k]=sym.organum.thermal.run(q)
            require(t==memo[k],'thermal replay mismatch')
        rr,nn=assemble(p,t); require(rr==r and nn==nodes,'network replay mismatch')
        for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
    def verify_reticulum(self):
        result=self.verify_symbiosis(); seen=set(); memo={}
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('reticulum:'): continue
                    r=self.get(c,rid); require(slot=='reticulum:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch'); self._verify_ret(c,s,rid,r,rid not in seen,memo); seen.add(rid)
        return {**result,'reticulum_reports':len(seen),'reticulum_replay':'PASS','distinct_thermal_replays':len(memo)}
