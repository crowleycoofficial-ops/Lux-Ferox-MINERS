"""Persist finite graph comparisons in NIDUS; deterministic replay."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from ignis_scientificus.campaign import IgnisWorld,REPORT as R114
from heterodoxia import engine as h
from polyphonia import engine as p
from agon_scientificus import engine as a
from fecunditas import engine as f
REPORT='campaign117:report'
def run():
    source=h.run();panels=p.run();agon=a.run(source);fecund=f.run(source,panels,agon)
    return {'schema':'polyphonia.campaign117.v1','polyphonia':panels,'agon_scientificus':agon,'fecunditas':fecund,'physical_validation':False}
class PolyphoniaWorld(IgnisWorld):
    def _report117(self,cx,s):
        rid=s['entities'].get(R114);require(rid is not None,'prior report missing')
        prior=self.get(cx,rid);require(prior['heterodoxia']==h.run(),'prior corpus mismatch')
        return {**run(),'prior_report':rid}
    def run_polyphonia117(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report117(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['fecunditas']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_polyphonia117(self):
        result=self.verify_ignis114();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(r==self._report117(cx,s),'replay mismatch');seen.add(rid)
                for item in r['fecunditas']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'polyphonia117_reports':len(seen),'polyphonia117_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=PolyphoniaWorld(path);head=w.init(15)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,()),(w.run_ignis114,()),(w.run_polyphonia117,())]:
            q=action('main',head,*args);head=q['head']
        w=PolyphoniaWorld(path);repeat=w.run_polyphonia117('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_polyphonia117()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
