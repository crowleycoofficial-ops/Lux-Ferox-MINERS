import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from spatial_veritas.engine import SpatialVeritasWorld
from adaptatio import engine as a
from morphometria import engine as m
from . import engine as g
P={'suite':'lots43_45_fixed_v1'}
MODEL='morphogenesis_ii.campaign.v1'
def run(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    x=a.run(a.P);y=m.run(x);z=g.run(x,y)
    return {'schema':MODEL,'parameters':dict(p),'reports':[x,y,z],'physical_validation':False,'residues':[{'source_schema':r['schema'],**item} for r in (x,y,z) for item in r['residues']]}
class CampaignWorld(SpatialVeritasWorld):
    def run_campaign(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid fixed suite');branch=branch_name(branch);slot='campaign45:'+sha(p)
        with self.conn() as c:
            s=self.state(c,expected);require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            if slot in s['entities']:
                rid=s['entities'][slot];r=self.get(c,rid);require(sha(r)==rid and r['parameters']==p,'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
        r=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');require(self.state(c,expected)==s,'state changed');require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_campaign(self):
        result=self.verify_spatial_veritas();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign45:'):continue
                    r=self.get(c,rid);require(slot=='campaign45:'+sha(r['parameters']) and sha(r)==rid,'report mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'campaign45_reports':len(seen),'campaign45_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        w=CampaignWorld(Path(d)/'world.db');head=w.init(10);r=w.run_campaign('main',head,P);repeat=w.run_campaign('main',r['head'],P)
        return {'receipt':r,'repeat':repeat,'report':w.inspect(r['report']),'integrity':w.verify_campaign()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
