"""Finite synthetic benchmark persisted alongside lot 132."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from contrafactualis.campaign import CausalWorld,REPORT as R132
from quaestio_optima.engine import run as questions
from experimentum_optimum.engine import run as experiments
from .engine import run as ignorance
REPORT='campaign135:report'
def run():
    return {'schema':'exploratio.campaign135.v1','quaestio_optima':questions(),'experimentum_optimum':experiments(),'ignorantia_structuralis':ignorance(),'physical_validation':False}
class ExploratioWorld(CausalWorld):
    def _report135(self,cx,s):
        rid=s['entities'].get(R132);require(rid is not None,'prior report missing')
        require(self.get(cx,rid)==self._report132(cx,s),'prior report mismatch')
        return {**run(),'prior_report':rid}
    def run_exploratio135(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report135(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['ignorantia_structuralis']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_exploratio135(self):
        result=self.verify_causal132();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report135(cx,s),'replay mismatch');seen.add(rid)
                for item in r['ignorantia_structuralis']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'exploratio135_reports':len(seen),'exploratio135_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=ExploratioWorld(path);head=w.init(21)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,()),(w.run_abductio129,()),(w.run_causal132,()),(w.run_exploratio135,())]:
            q=action('main',head,*args);head=q['head']
        w=ExploratioWorld(path);repeat=w.run_exploratio135('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_exploratio135()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
