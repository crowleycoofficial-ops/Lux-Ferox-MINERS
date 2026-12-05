"""Discrete civil paper-flow model; synthetic coefficients, no process instructions."""
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys
from synapse.engine import freeze, ResearchWorld

MODEL='ecogenesis.paper.v1'
SPEC={'model':MODEL,'scope':'synthetic paper-material accounting, not an actual manufacturing process',
      'units':{'mass':'g','energy':'nominal accounting units','time':'logical tick'},
      'batch':{'feed_g':100,'product_g':80,'scrap_g':20,'cost':4},
      'recovery':{'scrap_g':20,'recovered_g':15,'residue_g':5,'cost':2},
      'scheduling':'synchronous inputs from start of tick; production first for shared energy; recovered feed first',
      'physical_validation':False}
MASS=('virgin','recovered','product','scrap','residue')

def validate(p):
    keys(p,'initial_g energy_units ticks production_capacity recovery_capacity circular')
    for k,lo,hi in [('initial_g',0,1000000),('energy_units',0,1000000),('ticks',1,128),('production_capacity',0,100),('recovery_capacity',0,100)]:
        require(type(p[k]) is int and lo<=p[k]<=hi,'invalid '+k)
    require(type(p['circular']) is bool,'invalid circular flag')
    return freeze(p)

def simulate(parameters):
    p=validate(parameters); b={k:0 for k in MASS}; b['virgin']=p['initial_g']; b['energy']=p['energy_units']; b['spent']=0
    history=[]; total_prod=total_rec=total_reused=0
    for t in range(1,p['ticks']+1):
        before=dict(b); prod=min(p['production_capacity'],(b['virgin']+b['recovered'])//100,b['energy']//4)
        rec=min(p['recovery_capacity'],b['scrap']//20,(b['energy']-4*prod)//2) if p['circular'] else 0
        reuse=min(b['recovered'],100*prod); virgin=100*prod-reuse
        b['virgin']-=virgin; b['recovered']+=15*rec-reuse; b['product']+=80*prod; b['scrap']+=20*prod-20*rec; b['residue']+=5*rec
        cost=4*prod+2*rec; b['energy']-=cost; b['spent']+=cost
        mass_error=sum(b[k] for k in MASS)-p['initial_g']; energy_error=b['energy']+b['spent']-p['energy_units']
        require(min(b.values())>=0 and mass_error==0 and energy_error==0,'ledger invariant')
        total_prod+=prod; total_rec+=rec; total_reused+=reuse
        history.append({'tick':t,'before':before,'after':dict(b),'production_batches':prod,'recovery_batches':rec,'reused_g':reuse,'mass_error_g':mass_error,'energy_accounting_error':energy_error})
    residues=[{'kind':k,'grams':b[k],'next':'retain as separately classified material; no assumed recovery'} for k in ('scrap','residue') if b[k]]
    if b['recovered']: residues.append({'kind':'recovered_stock','grams':b['recovered'],'next':'available for subsequent modeled batches'})
    return {'schema':'ecogenesis.report.v1','spec':SPEC,'parameters':p,'history':history,'final':b,'metrics':{'production_batches':total_prod,'recovery_batches':total_rec,'reused_g':total_reused,'virgin_consumed_g':p['initial_g']-b['virgin'],'product_g':b['product'],'unprocessed_scrap_g':b['scrap'],'residue_g':b['residue'],'energy_spent_units':b['spent'],'physical_validations':0},'residues':residues,'check_passed':True}

def compare(parameters):
    p=validate(parameters); linear=simulate({**p,'circular':False}); circular=simulate({**p,'circular':True}); a,b=linear['metrics'],circular['metrics']
    return {'schema':'ecogenesis.comparison.v1','linear':linear,'circular':circular,'delta':{k:b[k]-a[k] for k in a},'scope':'fixed initial mass, energy and horizon; no physical validation'}

class EcoWorld(ResearchWorld):
    def run_eco(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); jid=sha({'model':MODEL,'parameters':p}); slot='ecogenesis:'+jid
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==simulate(p),'eco report replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            cost=p['ticks']; require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=simulate(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']:
                s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_eco(self):
        result=self.verify_research(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('ecogenesis:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='ecogenesis:'+sha({'model':MODEL,'parameters':p}) and r==simulate(p),'eco replay mismatch')
                    for item in r['residues']:
                        require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'eco residue missing')
                    ids.add(rid)
        return {**result,'eco_reports':len(ids),'eco_replay':'PASS'}
