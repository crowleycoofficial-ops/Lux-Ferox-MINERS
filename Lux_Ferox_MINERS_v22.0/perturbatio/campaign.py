"""Persist fixed mathematical replay with provenance in NIDUS."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from fecunditas.campaign import PolyphoniaWorld,REPORT as R117,run as prior_run
from heterodoxia.engine import run as source_run
from pressio import engine as p
from anti_slop_scientificum import engine as a
from . import engine as t
REPORT='campaign120:report'
def run(prior=None):
    prior=prior_run() if prior is None else prior;source=source_run();pressure=p.run(prior,source)
    return {'schema':'pressio.campaign120.v1','pressio':pressure,'anti_slop_scientificum':a.run(pressure,source),'perturbatio':t.run(source),'physical_validation':False}
class PressioWorld(PolyphoniaWorld):
    def _report120(self,cx,s):
        rid=s['entities'].get(R117);require(rid is not None,'prior report missing');prior=self.get(cx,rid)
        require(prior==self._report117(cx,s),'prior report mismatch')
        return {**run(prior),'prior_report':rid}
    def run_pressio120(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report120(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['perturbatio']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_pressio120(self):
        result=self.verify_polyphonia117();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report120(cx,s),'replay mismatch');seen.add(rid)
                for item in r['perturbatio']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'pressio120_reports':len(seen),'pressio120_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=PressioWorld(path);head=w.init(16)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,()),(w.run_pressio120,())]:
            q=action('main',head,*args);head=q['head']
        w=PressioWorld(path);repeat=w.run_pressio120('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_pressio120()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
