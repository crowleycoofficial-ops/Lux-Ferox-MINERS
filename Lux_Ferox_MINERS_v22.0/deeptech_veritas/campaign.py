"""Local, fixed synthetic campaign with NIDUS provenance and replay."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from frugalitas_physica.campaign import SubstrateWorld, REPORT as PRIOR
from geminus_digitalis import engine as g
from generalisatio import engine as gen
from . import engine as ver
REPORT='campaign90:report'

def run():
    return {'schema':'deeptech.campaign.v1','geminus':g.run(),'generalisatio':gen.run(),'deeptech':ver.run(),'physical_validation':False}

class TwinWorld(SubstrateWorld):
    def _twin_report(self,c,s):
        require(PRIOR in s['entities'],'lot87 report required')
        rid=s['entities'][PRIOR];self.get(c,rid)
        return {**run(),'lot87_report':rid}
    def run_twin(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._twin_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['deeptech']['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_twin(self):
        result=self.verify_substrates();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._twin_report(c,s),'twin replay mismatch');seen.add(rid)
                for item in r['deeptech']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'twin_reports':len(seen),'twin_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=TwinWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,())]:
            q=action('main',h,*args);h=q['head']
        w=TwinWorld(path);repeat=w.run_twin('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_twin()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
