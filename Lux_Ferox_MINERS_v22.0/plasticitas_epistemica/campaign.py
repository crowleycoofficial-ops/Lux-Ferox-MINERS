"""Lot 141, deterministic report and bounded NIDUS persistence."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from validatio_transversalis.campaign import RobustWorld,REPORT as R138
from ego_scientificum.engine import run as ego
from inertia_institutionalis.engine import run as inertia
from .engine import run as plastic
REPORT='campaign141:report'
@lru_cache(maxsize=1)
def _serialized():
    return json.dumps({'schema':'plasticitas.campaign141.v1','ego_scientificum':ego(),'inertia_institutionalis':inertia(),'plasticitas_epistemica':plastic(),'human_validation':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class PlasticWorld(RobustWorld):
    def _report141(self,cx,s):
        rid=s['entities'].get(R138);require(rid is not None,'prior report missing')
        require(self.get(cx,rid)==self._report138(cx,s),'prior report mismatch')
        return {**run(),'prior_report':rid}
    def run_plasticitas141(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report141(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['plasticitas_epistemica']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_plasticitas141(self):
        result=self.verify_robustitas138();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report141(cx,s),'replay mismatch');seen.add(rid)
                for item in r['plasticitas_epistemica']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'plasticitas141_reports':len(seen),'plasticitas141_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=PlasticWorld(path);head=w.init(23)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,()),(w.run_abductio129,()),(w.run_causal132,()),(w.run_exploratio135,()),(w.run_robustitas138,()),(w.run_plasticitas141,())]:
            q=action('main',head,*args);head=q['head']
        w=PlasticWorld(path);repeat=w.run_plasticitas141('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_plasticitas141()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
