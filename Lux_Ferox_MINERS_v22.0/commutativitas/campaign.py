"""Persist fixed mathematical morphisms and their predecessor reference."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from invariantia_universalis.campaign import UniversitasWorld,REPORT as R108
from morphismus import engine as m
from dualitas import engine as d
from commutativitas import engine as c
from oxygena_scientifica import engine as o
REPORT='campaign111:report'
def run():
    return {'schema':'morphismus.campaign111.v1','morphismus':m.run(),'dualitas':d.run(),'commutativitas':c.run(),'oxygena_scientifica':o.run(),'physical_validation':False}
class MorphismusWorld(UniversitasWorld):
    def _report111(self,cx,s):
        rid=s['entities'].get(R108);require(rid is not None,'prior report missing')
        prior=self.get(cx,rid);require(prior['translatio']['exact']==126,'prior corpus mismatch')
        return {**run(),'prior_report':rid}
    def run_morphismus111(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report111(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['commutativitas']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_morphismus111(self):
        result=self.verify_universitas108();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(r==self._report111(cx,s),'replay mismatch');seen.add(rid)
                for item in r['commutativitas']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'morphismus111_reports':len(seen),'morphismus111_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=MorphismusWorld(path);h=w.init(12)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,()),(w.run_morphismus111,())]:
            q=action('main',h,*args);h=q['head']
        w=MorphismusWorld(path);repeat=w.run_morphismus111('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_morphismus111()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
