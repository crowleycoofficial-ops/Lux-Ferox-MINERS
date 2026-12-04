"""Fixed offline thermal comparison, persistent reports and deterministic replay."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from deeptech_veritas.campaign import TwinWorld,REPORT as PRIOR
from invariantia_physica import engine as inv
from extrapolatio import engine as ex
from . import engine as hy
REPORT='campaign93:report'

def run():
    return {'schema':'hybrid.campaign.v1','invariantia':inv.run(),'extrapolatio':ex.run(),'hybrid':hy.run(),'physical_validation':False}

class HybridWorld(TwinWorld):
    def _hybrid_report(self,c,s):
        require(PRIOR in s['entities'],'lot90 report required')
        rid=s['entities'][PRIOR];self.get(c,rid)
        return {**run(),'lot90_report':rid}
    def run_hybrid(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._hybrid_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['hybrid']['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_hybrid(self):
        result=self.verify_twin();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._hybrid_report(c,s),'hybrid replay mismatch');seen.add(rid)
                for item in r['hybrid']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'hybrid_reports':len(seen),'hybrid_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=HybridWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,())]:
            q=action('main',h,*args);h=q['head']
        w=HybridWorld(path);repeat=w.run_hybrid('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_hybrid()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
