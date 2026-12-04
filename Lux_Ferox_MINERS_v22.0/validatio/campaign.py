"""Persist the bounded synthetic historical campaign in NIDUS."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from lacuna.campaign import MapWorld
from genealogia_historica import engine as hist
from palaeologia import engine as paleo
from quaestio import engine as q
from discriminatio import engine as d
from . import engine as v
P={'suite':'fixed_synthetic_historical_v1'}
MODEL='validatio.campaign.v1'
def run(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    a=hist.run();b=paleo.run();c=q.run(b);e=d.run(b,c);f=v.run(b,c,e)
    return {'schema':MODEL,'parameters':dict(p),'reports':[a,b,c,e,f],'physical_validation':False,'historical_validation':False,'residues':a['residues']+b['residues']+f['residues']}
class HistoricalWorld(MapWorld):
    def run_historical(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid fixed suite');branch=branch_name(branch);slot='campaign54:'+sha(p)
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
    def verify_historical(self):
        base=self.verify_map();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign54:'):continue
                    result=self.get(c,rid);require(slot=='campaign54:'+sha(result['parameters']) and sha(result)==rid,'report mismatch')
                    if rid not in seen:require(result==run(result['parameters']),'replay mismatch');seen.add(rid)
                    for item in result['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**base,'campaign54_reports':len(seen),'campaign54_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        w=HistoricalWorld(Path(d)/'world.db');g=w.init(10);receipt=w.run_historical('main',g,P);repeat=w.run_historical('main',receipt['head'],P)
        return {'receipt':receipt,'repeat':repeat,'report':w.inspect(receipt['report']),'integrity':w.verify_historical()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
