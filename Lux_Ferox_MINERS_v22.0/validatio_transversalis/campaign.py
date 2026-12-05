"""Reproducible bounded mathematical campaign, persisted in NIDUS."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from ignorantia_structuralis.campaign import ExploratioWorld,REPORT as R135
from robustitas_bayesiana.engine import run as robust
from observabilitas_ii.engine import run as observable
from .engine import run as validation
REPORT='campaign138:report'
@lru_cache(maxsize=1)
def _serialized():
    return json.dumps({'schema':'robustitas.campaign138.v1','robustitas_bayesiana':robust(),'observabilitas_ii':observable(),'validatio_transversalis':validation(),'physical_validation':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class RobustWorld(ExploratioWorld):
    def _report138(self,cx,s):
        rid=s['entities'].get(R135);require(rid is not None,'prior report missing')
        require(self.get(cx,rid)==self._report135(cx,s),'prior report mismatch')
        return {**run(),'prior_report':rid}
    def run_robustitas138(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report138(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['validatio_transversalis']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_robustitas138(self):
        result=self.verify_exploratio135();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report138(cx,s),'replay mismatch');seen.add(rid)
                for item in r['validatio_transversalis']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'robustitas138_reports':len(seen),'robustitas138_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=RobustWorld(path);head=w.init(22)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,()),(w.run_abductio129,()),(w.run_causal132,()),(w.run_exploratio135,()),(w.run_robustitas138,())]:
            q=action('main',head,*args);head=q['head']
        w=RobustWorld(path);repeat=w.run_robustitas138('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_robustitas138()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
