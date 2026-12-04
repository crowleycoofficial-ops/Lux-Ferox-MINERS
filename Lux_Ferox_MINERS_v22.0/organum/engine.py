"""Offline integrated civil resource-accounting demonstrator, no external actions."""
from computatio import engine as compute
from informatio import engine as info
from materia_prima import engine as matter
from cybernetica import engine as thermal
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import keys, require
from synapse.engine import freeze
import math

MODEL='organum.civil_accounting.v1'

def validate(p):
    keys(p,'material thermal codecs quantum_mK erasure_permille seed electric_budget_J')
    matter.validate(p['material']); thermal.validate(p['thermal'])
    require(isinstance(p['codecs'],list) and 1<=len(p['codecs'])<=4 and all(x in info.POLICIES for x in p['codecs']) and len(set(p['codecs']))==len(p['codecs']),'codecs')
    for mode in p['codecs']: info.validate(info_params(p,mode))
    require(type(p['electric_budget_J']) is int and 0<=p['electric_budget_J']<=10**12,'electric budget')
    return freeze(p)

def info_params(p,mode):
    return {'policy':mode,'thermal':p['thermal'],'quantum_mK':p['quantum_mK'],'erasure_permille':p['erasure_permille'],'seed':p['seed']}

def _assemble(p,t,m):
    require(m.get('schema')=='materia.report.v1' and m.get('parameters')==p['material'],'material provenance mismatch')
    # One physical observation set is used for every representation, not independent replications.
    observations={mode:info.run_from_thermal(info_params(p,mode),t) for mode in p['codecs']}
    h=m['heat_report']; mm=m['metrics']; tm=t['metrics']; hm=h['metrics']
    require(m['check_passed'] is True and h['check_passed'] is True and t['check_passed'] is True,'upstream check')
    require(all(v==0 for v in mm['component_balance_g'].values()) and hm['balance_J']==0,'conservation failure')
    nodes={'material':m,'energy':h,'thermal':t,**{'info:'+mode:r for mode,r in observations.items()}}
    refs={k:sha(v) for k,v in nodes.items()}
    require(all(r['upstream_sha256']==refs['thermal'] for r in observations.values()),'observation provenance')
    # Two explicitly disjoint services; ideal electric heater assumed for the greenhouse.
    # Sorting heat is already included in material electricity: never add ENERGIA electric twice.
    electricity=mm['total_electric_J']+tm['input_J']
    budget=p['electric_budget_J']; margin=budget-electricity
    require(math.isfinite(electricity),'nonfinite total')
    residues=[]
    for name,obj in nodes.items():
        for item in obj.get('residues',[]):
            residues.append({'node':name,'source_sha256':refs[name],'item':item,'stock_accounting':'reference_only'})
    # Energy residues are also linked explicitly; not counted as new stocks.
    if margin<0: residues.append({'node':'organum','item':{'kind':'shared_electric_budget_shortfall','J':-margin},'stock_accounting':'reference_only'})
    r={'schema':'organum.report.v1','model':MODEL,'parameters':p,'nodes':refs,
       'edges':[{'source':'energy','target':'material','kind':'embedded_auxiliary_heat_service'},*({'source':'thermal','target':'info:'+x,'kind':'same_observations'} for x in p['codecs'])],
       'flux':{'matter':{'unit':'g','initial':mm['initial_g'],'sorted':mm['sorted_bins_g'],'residual':mm['residue_g'],'correct':mm['correct_g'],'balance_by_component':mm['component_balance_g']},
               'energy':{'unit':'J','sorting_electric':mm['sorting_electric_J'],'auxiliary_electric':mm['heat_electric_J'],'greenhouse_ideal_electric':tm['input_J'],'total_electric':electricity,'shared_budget':budget,'budget_margin':margin,'auxiliary_heat_balance':hm['balance_J'],'greenhouse_heat_balance':tm['total_balance_J'],'auxiliary_heat_unmet':hm['unmet_J']},
               'information':{'unit':'byte','alternative_payloads':{k:r['metrics'] for k,r in observations.items()},'shared_thermal_sha256':refs['thermal'],'independent_observation_sets':1},
               'calculation':{'unit':'request','requested_thermal_calculations':len(p['codecs']),'distinct_thermal_calculations':1,'equivalent_batch_requests':len(p['codecs'])-1,'actual_calls':'see separate operational receipt'}},
       'plan_resource_feasible':m['plan_resource_feasible'] and margin>=0,'check_passed':True,'residues':residues,'physical_validations':0,
       'scope':'synthetic dry recycling and independent ideal greenhouse heat service; shared electric accounting only, not a physical plant coupling; no compute electricity measured'}
    return freeze(r),nodes

def run(parameters,cache):
    p=validate(parameters); require(isinstance(cache,compute.Cache),'cache required')
    # Requests represent separate encodings of the identical thermal calculation.
    receipt=compute.run({'jobs':[p['thermal'] for _ in p['codecs']],'workers':1},'cached_sequential',cache)
    t=cache.get(compute.key(p['thermal'],receipt['fingerprint']),p['thermal'])
    require(t is not None and all(x==sha(t) for x in receipt['result_sha256']),'cache provenance mismatch')
    r,nodes=_assemble(p,t,matter.run(p['material']))
    return {'report':r,'objects':nodes,'compute_receipt':receipt}

class OrganumWorld(info.InformatioWorld):
    def run_organum(self,branch,expected,parameters,cache):
        p=validate(parameters); branch=branch_name(branch); slot='organum:'+sha({'model':MODEL,'parameters':p}); cost=p['thermal']['steps']+2+len(p['codecs'])
        with self.conn() as c:
            s=self.state(c,expected); require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; r=self.get(c,rid)
                require(r['parameters']==p,'stored parameter mismatch')
                self._verify_report(c,s,rid,r,deep=False)
                return {'head':expected,'report':rid,'reused':True,'cost_units':0,'compute_receipt':None}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        bundle=run(p,cache); r=bundle['report']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed')
            for k,v in bundle['objects'].items(): require(self.put(c,v)==r['nodes'][k],'node hash mismatch')
            rid=self.put(c,r); s['entities'][slot]=rid
            for item in r['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost,'compute_receipt':bundle['compute_receipt']}
    def _verify_report(self,c,s,rid,r,deep=False,thermal_memo=None):
        p=validate(r['parameters']); nodes={k:self.get(c,v) for k,v in r['nodes'].items()}
        if deep:
            key=sha(p['thermal']); memo=thermal_memo if thermal_memo is not None else {}
            if key not in memo: memo[key]=thermal.run(p['thermal'])
            require(nodes['thermal']==memo[key] and nodes['material']==matter.run(p['material']),'scientific replay mismatch')
        reconstructed,expected_nodes=_assemble(p,nodes['thermal'],nodes['material'])
        require(r==reconstructed and nodes==expected_nodes,'organum replay mismatch')
        for item in r['residues']:
            require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'organum residue missing')
    def verify_organum(self):
        result=self.verify_information(); seen=set(); memo={}
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('organum:'): continue
                    r=self.get(c,rid); require(slot=='organum:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    self._verify_report(c,s,rid,r,deep=rid not in seen,thermal_memo=memo); seen.add(rid)
        return {**result,'organum_reports':len(seen),'organum_replay':'PASS','distinct_thermal_replays':len(memo)}
