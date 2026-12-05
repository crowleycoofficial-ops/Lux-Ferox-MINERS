"""Persist fixed cross-domain evidence and its predecessor reference."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from demonstratio.campaign import CompositaWorld,REPORT as R105
from canonica import engine as c
from translatio_scientifica import engine as t
from . import engine as i
REPORT='campaign108:report'
def run():
    return {'schema':'universitas.campaign108.v1','canonica':c.run(),'translatio':t.run(),'invariantia':i.run(),'physical_validation':False}
class UniversitasWorld(CompositaWorld):
    def _report108(self,cx,s):
        rid=s['entities'].get(R105);require(rid is not None,'prior report missing')
        prior=self.get(cx,rid);require(prior['demonstratio']['exact']==42,'prior corpus mismatch')
        return {**run(),'prior_report':rid}
    def run_universitas108(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected)
            require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report108(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['invariantia']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_universitas108(self):
        result=self.verify_composita105();seen=set()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(r==self._report108(cx,s),'replay mismatch');seen.add(rid)
                for item in r['invariantia']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'universitas108_reports':len(seen),'universitas108_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=UniversitasWorld(path);h=w.init(11)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,()),(w.run_universitas108,())]:
            q=action('main',h,*args);h=q['head']
        w=UniversitasWorld(path);repeat=w.run_universitas108('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_universitas108()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
