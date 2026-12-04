import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from quorum_veritas.campaign import QuorumWorld
from pertinentia import engine as pert
from parcimonia import engine as parc
from . import engine as dyn
P={'suite':'fixed_quorum_dynamics_v1'}

def run():
    modules={'pertinentia':pert,'parcimonia':parc,'quorum_dynamica':dyn}
    reports={n:m.run() for n,m in modules.items()}
    return {'schema':'quorum_dynamics_campaign.report.v1',**reports,'physical_validation':False,'residues':[r for v in reports.values() for r in v['residues']]}

class DynamicsWorld(QuorumWorld):
    def run_dynamics(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid suite');branch=branch_name(branch);slot='campaign72:'+sha(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            if slot in s['entities']:
                rid=s['entities'][slot];require(self.get(c,rid)==run(),'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            r=run();rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_dynamics(self):
        result=self.verify_quorum();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign72:'):continue
                    r=self.get(c,rid);require(slot=='campaign72:'+sha(P) and sha(r)==rid,'report mismatch')
                    if rid not in seen:require(r==run(),'replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'campaign72_reports':len(seen),'campaign72_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        w=DynamicsWorld(Path(d)/'world.db');g=w.init(10);r=w.run_dynamics('main',g,P);again=w.run_dynamics('main',r['head'],P)
        return {'receipt':r,'repeat':again,'report':w.inspect(r['report']),'integrity':w.verify_dynamics()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
