"""Bounded offline material-flow accounting for civil dry paper/glass sorting."""
from fractions import Fraction
from energia.engine import EnergiaWorld, run as heat_run, validate as heat_validate, integer
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import keys, require
from synapse.engine import freeze

MODEL='materia.sorting.v1'
COMPONENTS=('paper','glass','other')
BINS=('paper_bin','glass_bin','residue')
POLICIES=('single','recirculate')
SPEC={'model':MODEL,'scope':'synthetic dry civil recycling stream; no chemical or equipment design','units':{'mass':'g','energy':'J','routing':'permille'},'assumptions':['declared routing fractions are not measured separation efficiencies','components are unchanged, no chemical transformation or moisture model','integer gram rounding assigns remainder to residue','one or two passes with second pass fed solely by first residue','declared sorting electricity and auxiliary low-temperature heat per gram; heat service is an accounting proxy','heat service evaluated by ENERGIA, not a physical drying model','sorting is a planned material balance, not an executed process'],'physical_validation':False}

def mass_map(p):
    keys(p,'paper glass other')
    return {k:integer(p[k],0,1000000) for k in COMPONENTS}

def validate(p):
    keys(p,'policy feed_g routing_permille sorting_J_per_g sorting_budget_J heat_J_per_g heat')
    require(p['policy'] in POLICIES,'policy'); mass_map(p['feed_g']); require(0<sum(p['feed_g'].values())<=1000000,'feed mass')
    keys(p['routing_permille'],'paper glass other')
    for k in COMPONENTS:
        row=p['routing_permille'][k]; keys(row,'paper_bin glass_bin')
        require(sum(integer(v,0,1000) for v in row.values())<=1000,'routing sum')
    for k,hi in [('sorting_J_per_g',1000),('sorting_budget_J',2000000000),('heat_J_per_g',100)]: integer(p[k],0,hi)
    h=heat_validate(p['heat']); require(len(h['source_J'])==2 and h['demand_J']==[0,0] and h['initial_J']==0,'heat template must have two zero-demand intervals and empty store')
    return freeze(p)

def split(feed,routing):
    out={b:{k:0 for k in COMPONENTS} for b in BINS}
    for k in COMPONENTS:
        a=feed[k]*routing[k]['paper_bin']//1000; b=feed[k]*routing[k]['glass_bin']//1000
        out['paper_bin'][k]=a; out['glass_bin'][k]=b; out['residue'][k]=feed[k]-a-b
        require(sum(out[x][k] for x in BINS)==feed[k] and out['residue'][k]>=0,'component balance')
    return out

def fraction(a,b):
    if not b: return None
    x=Fraction(a,b); return {'numerator':x.numerator,'denominator':x.denominator,'approx':float(x)}

def run(parameters):
    p=validate(parameters); feed=p['feed_g']; remaining=dict(feed); products={b:{k:0 for k in COMPONENTS} for b in BINS[:2]}; budget=p['sorting_budget_J']; history=[]; heat_demand=[]
    for i in range(2):
        mass=sum(remaining.values()); cost=mass*p['sorting_J_per_g']; planned=(i==0 or p['policy']=='recirculate') and mass>0
        used=planned and cost<=budget
        if used:
            incoming=dict(remaining); out=split(incoming,p['routing_permille']); budget-=cost
            for b in products:
                for k in COMPONENTS: products[b][k]+=out[b][k]
            remaining=out['residue']; heat_demand.append(mass*p['heat_J_per_g'])
            history.append({'step':i+1,'status':'PLANNED','input_g':incoming,'outputs_g':out,'sorting_J':cost,'heat_demand_J':heat_demand[-1]})
        else:
            heat_demand.append(0); history.append({'step':i+1,'status':'BUDGET_INSUFFICIENT' if planned else 'NOT_REQUESTED_OR_EMPTY','input_g':dict(remaining),'outputs_g':None,'sorting_J':0,'heat_demand_J':0})
    balance={k:feed[k]-sum(products[b][k] for b in products)-remaining[k] for k in COMPONENTS}; require(all(v==0 for v in balance.values()),'component balance')
    heat=heat_run({**p['heat'],'demand_J':heat_demand}); energy=heat['metrics']; sorting=p['sorting_budget_J']-budget
    quality={}
    for k,b in [('paper','paper_bin'),('glass','glass_bin')]:
        quality[k]={'correct_g':products[b][k],'bin_g':sum(products[b].values()),'purity':fraction(products[b][k],sum(products[b].values())),'recovery':fraction(products[b][k],feed[k])}
    metrics={'initial_g':sum(feed.values()),'sorted_bins_g':sum(sum(v.values()) for v in products.values()),'correct_g':sum(v['correct_g'] for v in quality.values()),'residue_g':sum(remaining.values()),'component_balance_g':balance,'sorting_electric_J':sorting,'heat_electric_J':energy['electric_J'],'total_electric_J':sorting+energy['electric_J'],'heat_demand_J':energy['demand_J'],'heat_unmet_J':energy['unmet_J'],'heat_recovered_J':energy['direct_J']+energy['discharge_J'],'sorting_budget_remaining_J':budget,'planned_passes':sum(h['status']=='PLANNED' for h in history)}
    residues=[{'kind':'material_residue','composition_g':remaining}]
    for k,b in [('paper','paper_bin'),('glass','glass_bin')]:
        contaminants={c:v for c,v in products[b].items() if c!=k and v};
        if contaminants: residues.append({'kind':'bin_contamination','bin':b,'composition_g':contaminants})
    for h in history:
        if h['status']=='BUDGET_INSUFFICIENT': residues.append({'kind':'sorting_budget_insufficient','step':h['step']})
    if energy['unmet_J']: residues.append({'kind':'auxiliary_heat_unmet','energy_J':energy['unmet_J']})
    feasible=metrics['planned_passes']>0 and not energy['unmet_J'] and not any(h['status']=='BUDGET_INSUFFICIENT' for h in history)
    return freeze({'schema':'materia.report.v1','spec':SPEC,'parameters':p,'history':history,'products_g':products,'residue_g':remaining,'quality':quality,'heat_report':heat,'metrics':metrics,'check_passed':True,'plan_resource_feasible':feasible,'residues':residues,'physical_validations':0})

def compare(parameters):
    p=validate(parameters); return {'schema':'materia.comparison.v1','reports':{x:run({**p,'policy':x}) for x in POLICIES}}

class MateriaWorld(EnergiaWorld):
    def run_materia(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='materia:'+sha({'model':MODEL,'parameters':p}); cost=2
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'materia replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_materia(self):
        result=self.verify_energia(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('materia:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='materia:'+sha({'model':MODEL,'parameters':p}) and r==run(p),'materia replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'materia residue missing')
                    ids.add(rid)
        return {**result,'materia_reports':len(ids),'materia_replay':'PASS'}
