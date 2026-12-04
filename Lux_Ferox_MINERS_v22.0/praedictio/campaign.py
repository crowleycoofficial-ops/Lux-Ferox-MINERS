"""Fixed explanatory comparison, persisted and replayed in NIDUS."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from discontinuitas.campaign import DiscontinuitasWorld,REPORT as R126,run as prior126
from mutatio_epistemica.campaign import REPORT as R123,run as prior123
from abductio.engine import run as historical
from parsimonia_explicativa.engine import run as comparison
from .engine import run as heldout
REPORT='campaign129:report'
def run(prior=None):
    prior=prior123() if prior is None else prior
    h=historical(prior);e=heldout()
    return {'schema':'abductio.campaign129.v1','abductio':h,'parsimonia_explicativa':comparison(h,e),'praedictio':e,'physical_validation':False}
class AbductioWorld(DiscontinuitasWorld):
    def _report129(self,cx,s):
        rid=s['entities'].get(R126);old=s['entities'].get(R123);require(rid is not None and old is not None,'prior reports missing')
        prior=self.get(cx,old);require(self.get(cx,rid)=={**prior126(prior),'prior_report':old},'prior report mismatch')
        return {**run(prior),'prior_report':rid}
    def run_abductio129(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report129(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['praedictio']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_abductio129(self):
        result=self.verify_discontinuitas126();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report129(cx,s),'replay mismatch');seen.add(rid)
                for item in r['praedictio']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'abductio129_reports':len(seen),'abductio129_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=AbductioWorld(path);head=w.init(19)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,()),(w.run_abductio129,())]:
            q=action('main',head,*args);head=q['head']
        w=AbductioWorld(path);repeat=w.run_abductio129('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_abductio129()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
