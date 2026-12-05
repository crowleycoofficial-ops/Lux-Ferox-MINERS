"""Abstract discrete resource ecology. No biological organism or wet-lab model."""
from ecogenesis.engine import EcoWorld
from nidus_ferox.engine import sha, branch_name
from nidus_ferox.models import require, keys
from synapse.engine import freeze
MODEL='biosphera.guilds.v1'
MASS=('nutrient','producer','recycler','detritus')
SPEC={'model':MODEL,'scope':'abstract token ecology, no organism, real kinetics or physical units',
      'units':{'mass':'material tokens','energy':'nominal accounting units','time':'logical tick'},
      'rules':'start-of-tick inputs; turnover to detritus; producer births from nutrient; recycler births from detritus; recycling catalyzed by surviving recycler population; no same-tick reuse; priority producer births then recycler births then recovery',
      'physical_validation':False}

def validate(p):
    keys(p,'nutrient producer recycler detritus energy ticks producer_cap recycler_cap recovery_cap recycle shock_tick shock_percent')
    for k in MASS+('energy',): require(type(p[k]) is int and 0<=p[k]<=100000,'invalid '+k)
    for k in ('producer_cap','recycler_cap','recovery_cap'): require(type(p[k]) is int and 0<=p[k]<=1000,'invalid '+k)
    require(type(p['ticks']) is int and 1<=p['ticks']<=128,'invalid ticks')
    require(type(p['shock_tick']) is int and 0<=p['shock_tick']<=p['ticks'],'invalid shock tick')
    require(type(p['shock_percent']) is int and 0<=p['shock_percent']<=100,'invalid shock percentage')
    require(type(p['recycle']) is bool,'invalid recycle flag')
    return freeze(p)

def simulate(parameters):
    p=validate(parameters); b={k:p[k] for k in MASS}; b.update(energy=p['energy'],spent=0)
    initial_mass=sum(b[k] for k in MASS); history=[]; totals=dict(producer_births=0,recycler_births=0,recovered=0,turnover=0,shock_loss=0)
    for tick in range(1,p['ticks']+1):
        old=dict(b); a,z=old['producer'],old['recycler']; da=(a+9)//10; dz=(z+9)//10
        sa=(a-da)*p['shock_percent']//100 if tick==p['shock_tick'] else 0
        sz=(z-dz)*p['shock_percent']//100 if tick==p['shock_tick'] else 0
        alive_a=a-da-sa; alive_z=z-dz-sz
        # All consuming activities require surviving population and pre-existing feed.
        ba=min(p['producer_cap'],alive_a//2,old['nutrient'],old['energy'])
        bz=min(p['recycler_cap'],alive_z//3,old['detritus'],old['energy']-ba)
        rec=min(p['recovery_cap'],alive_z//2,old['detritus']-bz,old['energy']-ba-bz) if p['recycle'] else 0
        cost=ba+bz+rec
        b={'nutrient':old['nutrient']-ba+rec,'producer':alive_a+ba,'recycler':alive_z+bz,
           'detritus':old['detritus']+da+dz+sa+sz-bz-rec,'energy':old['energy']-cost,'spent':old['spent']+cost}
        err=sum(b[k] for k in MASS)-initial_mass; ee=b['energy']+b['spent']-p['energy']
        require(min(b.values())>=0 and err==0 and ee==0,'ecology ledger invariant')
        events={'producer_births':ba,'recycler_births':bz,'recovered':rec,'turnover':da+dz,'shock_loss':sa+sz}
        for k,v in events.items(): totals[k]+=v
        history.append({'tick':tick,'before':old,'after':dict(b),'events':events,'mass_error':err,'energy_error':ee})
    residues=[{'kind':'detritus_stock','tokens':b['detritus'],'next':'retain for alternative abstract recovery scenarios'}] if b['detritus'] else []
    for k in ('producer','recycler'):
        if b[k]==0: residues.append({'kind':'guild_extinction','guild':k,'next':'compare initial conditions and resource constraints'})
    return {'schema':'biosphera.report.v1','spec':SPEC,'parameters':p,'history':history,'final':b,'metrics':{**totals,'initial_mass':initial_mass,'final_living':b['producer']+b['recycler'],'living_token_ticks':sum(h['after']['producer']+h['after']['recycler'] for h in history),'coexistence_ticks':sum(h['after']['producer']>0 and h['after']['recycler']>0 for h in history),'energy_spent':b['spent'],'physical_validations':0},'residues':residues,'check_passed':True}

def compare(parameters):
    p=validate(parameters); a=simulate({**p,'recycle':False}); b=simulate({**p,'recycle':True}); return {'schema':'biosphera.comparison.v1','control':a,'circular':b,'delta':{k:b['metrics'][k]-a['metrics'][k] for k in a['metrics']},'scope':'same initial conditions, single recovery toggle; no inference beyond token model'}

class BioWorld(EcoWorld):
    def run_bio(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='biosphera:'+sha({'model':MODEL,'parameters':p}); cost=p['ticks']
        with self.conn() as c:
            s=self.state(c,expected); row=c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone(); require(row is not None and row[0]==expected,'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==simulate(p),'biosphera replay mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
        report=simulate(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); require(self.state(c,expected)==s,'state changed'); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1; head=self.commit(c,branch,expected,s)
        return {'head':head,'report':rid,'reused':False,'cost_units':cost}
    def verify_bio(self):
        result=self.verify_eco(); ids=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('biosphera:'): continue
                    r=self.get(c,rid); p=r['parameters']; require(slot=='biosphera:'+sha({'model':MODEL,'parameters':p}) and r==simulate(p),'biosphera replay mismatch')
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'biosphera residue missing')
                    ids.add(rid)
        return {**result,'bio_reports':len(ids),'bio_replay':'PASS'}
