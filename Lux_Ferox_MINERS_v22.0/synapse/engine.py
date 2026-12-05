"""Structured, local scientific interface for bounded civil thermal experiments."""
import math
from nidus_ferox.engine import sha, branch_name
from nidus_ferox import models as base
from physical_framework.engine import PhysicalWorld
from physical_framework import models as phys
import registry

require=base.require
# Fixed, inspectable experiment templates, not an arbitrary code/agent interface.
TEMPLATES={
 'laminate_orientation': {'model':'thermal.panel.v1','factor':'topology','levels':['parallel','series'],'observable':'conductance','unit':'W/(m2 K)','direction':'decrease'},
 'panel_thickness': {'model':'thermal.panel.v1','factor':'thickness','levels':[.1,.2],'observable':'conductance','unit':'W/(m2 K)','direction':'decrease'},
 'indoor_boundary': {'model':'physical.indoor_buffer.v1','factor':'closed','levels':[False,True],'observable':'T_final','unit':'degC','direction':'increase'},
}

def freeze(x): return registry.load(registry.canonical(x))

def discover():
    return freeze({'schema':'synapse.catalog.v1','models':{**base.CATALOG,**phys.CATALOG},'templates':TEMPLATES,'execution':'bounded local thermal contrasts only','physical_validation':False})

def plan(template,parameters,direction=None,min_effect=.01):
    require(isinstance(template,str) and template in TEMPLATES,'unknown template')
    t=TEMPLATES[template]; direction=t['direction'] if direction is None else direction
    require(direction in ('increase','decrease'),'invalid direction')
    threshold=base.real(min_effect,.000001,10.)
    require(isinstance(parameters,dict) and t['factor'] not in parameters,'factor must not be in fixed parameters')
    validator=phys.validate if t['model'] in phys.CATALOG else base.validate
    jobs=[]
    for value in t['levels']:
        p={**parameters,t['factor']:value}; validator(t['model'],p); jobs.append({'model':t['model'],'parameters':p})
    return freeze({'schema':'synapse.plan.v1','template':template,'fixed_parameters':parameters,'factor':t['factor'],'levels':t['levels'],'observable':t['observable'],'unit':t['unit'],'direction':direction,'min_effect':threshold,'jobs':jobs,'roles':['PROPOSER','CRITIC','RECORDER'],'scope':'deterministic civil model contrast; no physical validation'})

def check_plan(p):
    require(isinstance(p,dict) and p.get('schema')=='synapse.plan.v1','invalid plan')
    require(p==plan(p['template'],p['fixed_parameters'],p['direction'],p['min_effect']),'plan differs from template')
    return p

def assess(p,records):
    check_plan(p); require(len(records)==2,'two observations required')
    values=[]; refs=[]; failures=[]
    for j,r in zip(p['jobs'],records):
        require(r.get('schema')=='nidus.experiment.v1' and r['job']==j and r['job_id']==sha(j) and r['physical_validation'] is False,'observation mismatch')
        refs.append(sha(r))
        val=r.get('data',{}).get('observables',{}).get(p['observable'])
        if r['status']!='MODEL_CHECK_PASSED' or type(val) not in (int,float) or not math.isfinite(val): failures.append(r['status']); values.append(None)
        else: values.append(val)
    delta=None; signed=None
    if failures: verdict='INCONCLUSIVE_NUMERICAL_CONTROL'
    else:
        delta=values[1]-values[0]; signed=delta if p['direction']=='increase' else -delta
        if signed>=p['min_effect']: verdict='SUPPORTED_IN_MODEL'
        elif signed<=-p['min_effect']: verdict='CONTRADICTED_IN_MODEL'
        else: verdict='INCONCLUSIVE_EFFECT'
    return {'schema':'synapse.assessment.v1','plan':p,'plan_id':sha(p),'result_ids':refs,'values':values,'delta':delta,'signed_effect':signed,'verdict':verdict,'critic':{'failed_controls':failures,'single_factor_contrast':True,'independent_physical_evidence':False,'causality_scope':'intervention within fixed deterministic model only','uncertainty':'not estimated'},'physical_validation':False}

class ResearchWorld(PhysicalWorld):
    def research(self,branch,expected,p):
        p=freeze(p); check_plan(p); branch=branch_name(branch); key='synapse:'+sha(p)
        head,s=self.head(branch); require(head==expected,'stale branch head')
        if key in s['entities']:
            rid=s['entities'][key]; a=self.inspect(rid)
            require(a==assess(p,[self.inspect(r) for r in a['result_ids']]) and all(r in s['results'] for r in a['result_ids']),'stored assessment mismatch')
            return {'head':head,'assessment_id':rid,'assessment':a,'new_results':0,'reused_assessment':True,'cost_units':0}
        # Persist the protocol before invoking either solver. Existing observations may be reused,
        # so this is not a claim of blinded or prospective independent evidence.
        pk='synapse-plan:'+sha(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            if pk not in s['entities']:
                s['entities'][pk]=self.put(c,p); s['parent']=expected; s['tick']+=1
                expected=self.commit(c,branch,expected,s)
            else: require(self.get(c,s['entities'][pk])==p,'registered plan mismatch')
        run=self.run_physical if p['jobs'][0]['model'] in phys.CATALOG else self.run
        execution=run(branch,expected,p['jobs']); head=execution['head']
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,head)
            ids={self.get(c,r)['job_id']:r for r in s['results']}
            records=[self.get(c,ids[sha(j)]) for j in p['jobs']]
            assessment=assess(p,records); rid=self.put(c,assessment)
            s['entities'][key]=rid
            if assessment['verdict']!='SUPPORTED_IN_MODEL':
                s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':{'kind':assessment['verdict'],'next':'review hypothesis, effect threshold and model assumptions'}}))
            s['parent']=head; s['tick']+=1; final=self.commit(c,branch,head,s)
        return {'head':final,'assessment_id':rid,'assessment':assessment,'new_results':execution['new_results'],'reused_assessment':False,'cost_units':execution['cost_units']}

    def knowledge(self,branch='main'):
        head,s=self.head(branch)
        return {'schema':'synapse.knowledge.v1','head':head,'assessments':[{'id':v,**self.inspect(v)} for k,v in sorted(s['entities'].items()) if k.startswith('synapse:')],'physical_validation':False}

    def verify_research(self):
        report=self.verify(); count=0
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states').fetchall():
                s=self.state(c,sid)
                for key,rid in s['entities'].items():
                    if key.startswith('synapse-plan:'):
                        p=self.get(c,rid); check_plan(p); require(key=='synapse-plan:'+sha(p) and rid==sha(p),'plan identity mismatch')
                    if not key.startswith('synapse:'): continue
                    a=self.get(c,rid); require(key=='synapse:'+sha(a['plan']),'assessment key mismatch')
                    require(s['entities'].get('synapse-plan:'+a['plan_id'])==a['plan_id'],'registered plan missing')
                    require(all(r in s['results'] for r in a['result_ids']),'assessment results absent from state')
                    require(a==assess(a['plan'],[self.get(c,r) for r in a['result_ids']]),'assessment replay mismatch'); count+=1
        return {**report,'assessment_state_links_verified':count}
