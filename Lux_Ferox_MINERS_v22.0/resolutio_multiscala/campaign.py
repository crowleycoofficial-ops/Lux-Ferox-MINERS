"""Fixed offline temporal resolution comparison, persistent reports and deterministic replay."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from surrogatus_hybridus.campaign import HybridWorld,REPORT as PRIOR
from certitudo_numerica import engine as inv
from spectralia import engine as ex
from . import engine as hy
REPORT='campaign96:report'

def run():
    return {'schema':'resolution.campaign.v1','certitudo':inv.run(),'spectralia':ex.run(),'resolution':hy.run(),'physical_validation':False}

class ResolutionWorld(HybridWorld):
    def _resolution_report(self,c,s):
        require(PRIOR in s['entities'],'lot93 report required')
        rid=s['entities'][PRIOR];self.get(c,rid)
        return {**run(),'lot93_report':rid}
    def run_resolution(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._resolution_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['resolution']['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_resolution(self):
        result=self.verify_hybrid();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._resolution_report(c,s),'resolution replay mismatch');seen.add(rid)
                for item in r['resolution']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'resolution_reports':len(seen),'resolution_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=ResolutionWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,())]:
            q=action('main',h,*args);h=q['head']
        w=ResolutionWorld(path);repeat=w.run_resolution('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_resolution()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
