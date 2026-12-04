"""Persist and replay the fixed offline archive map in NIDUS."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from revalorisatio.campaign import ReviewWorld as Previous
from cartographia import engine as m
from genealogia import engine as e
from . import engine as r
P={'suite':'fixed_archive_v57_map_v1'}
MODEL='lacuna.campaign.v1'
def run(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    x=m.run();y=e.run(x);z=r.run(x,y)
    return {'schema':MODEL,'parameters':dict(p),'reports':[x,y,z],'physical_validation':False,'residues':z['residues']}
class MapWorld(Previous):
    def run_map(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid fixed suite');branch=branch_name(branch);slot='campaign51:'+sha(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            if slot in s['entities']:
                rid=s['entities'][slot];require(self.get(c,rid)==run(p),'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            result=run(p);rid=self.put(c,result);s['entities'][slot]=rid
            for item in result['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1
            head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_map(self):
        base=self.verify_review();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign51:'):continue
                    result=self.get(c,rid);require(slot=='campaign51:'+sha(result['parameters']) and sha(result)==rid,'report mismatch')
                    if rid not in seen:require(result==run(result['parameters']),'replay mismatch');seen.add(rid)
                    for item in result['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**base,'campaign51_reports':len(seen),'campaign51_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        w=MapWorld(Path(d)/'world.db');g=w.init(10);receipt=w.run_map('main',g,P);repeat=w.run_map('main',receipt['head'],P)
        return {'receipt':receipt,'repeat':repeat,'report':w.inspect(receipt['report']),'integrity':w.verify_map()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
