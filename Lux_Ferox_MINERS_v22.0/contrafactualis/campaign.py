"""Deterministic finite SCM campaign; persist in NIDUS with historical linkage."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from praedictio.campaign import AbductioWorld,REPORT as R129
from causalitas.engine import run as observation
from interventio.engine import run as intervention
from .engine import run as counterfactual
REPORT='campaign132:report'
def run():
    return {'schema':'causalitas.campaign132.v1','causalitas':observation(),'interventio':intervention(),'contrafactualis':counterfactual(),'physical_validation':False}
class CausalWorld(AbductioWorld):
    def _report132(self,cx,s):
        rid=s['entities'].get(R129);require(rid is not None,'prior report missing')
        require(self.get(cx,rid)==self._report129(cx,s),'prior report mismatch')
        return {**run(),'prior_report':rid}
    def run_causal132(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report132(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['contrafactualis']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_causal132(self):
        result=self.verify_abductio129();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report132(cx,s),'replay mismatch');seen.add(rid)
                for item in r['contrafactualis']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'causal132_reports':len(seen),'causal132_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=CausalWorld(path);head=w.init(20)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,()),(w.run_abductio129,()),(w.run_causal132,())]:
            q=action('main',head,*args);head=q['head']
        w=CausalWorld(path);repeat=w.run_causal132('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_causal132()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
