"""Fixed representation comparison with historical provenance."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from mutatio_epistemica.campaign import DynamicaWorld,REPORT as R123,run as prior_run
from heterodoxia.engine import run as source_run
from paradigma.engine import run as paradigms
from anomalia.engine import run as anomalies
from .engine import run as defects
REPORT='campaign126:report'
def run(prior=None):
    prior=prior_run() if prior is None else prior
    old=source_run()['cases'];new=prior['novitas']['new_cases']
    return {'schema':'discontinuitas.campaign126.v1','paradigma':paradigms(old,new),'anomalia':anomalies(old,new),'discontinuitas':defects(old,new),'physical_validation':False}
class DiscontinuitasWorld(DynamicaWorld):
    def _report126(self,cx,s):
        rid=s['entities'].get(R123);require(rid is not None,'prior report missing');prior=self.get(cx,rid)
        require(prior==self._report123(cx,s),'prior report mismatch')
        return {**run(prior),'prior_report':rid}
    def run_discontinuitas126(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report126(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['discontinuitas']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_discontinuitas126(self):
        result=self.verify_dynamica123();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report126(cx,s),'replay mismatch');seen.add(rid)
                for item in r['discontinuitas']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'discontinuitas126_reports':len(seen),'discontinuitas126_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=DiscontinuitasWorld(path);head=w.init(18)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,()),(w.run_dynamica123,()),(w.run_discontinuitas126,())]:
            q=action('main',head,*args);head=q['head']
        w=DiscontinuitasWorld(path);repeat=w.run_discontinuitas126('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_discontinuitas126()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
