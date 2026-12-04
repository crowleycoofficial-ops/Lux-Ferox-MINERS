"""Persist fixed low-rank thermal deductions and their provenance."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from emergentia_scientifica.campaign import SynthesisWorld,REPORT as R102
from combinatoria_scientifica import engine as corpus
from transformatio import engine as nexus
from . import engine as emergence
REPORT='campaign105:report'
def run(prior=None):
    return {'schema':'composita.campaign105.v1','combinatoria':corpus.run(),'transformatio':nexus.run(),'demonstratio':emergence.run(),'prior_emergentia_sha256':sha(prior['emergentia']) if prior else None,'physical_validation':False}
class CompositaWorld(SynthesisWorld):
    def _report105(self,c,s):
        rid=s['entities'].get(R102);require(rid is not None,'prior report missing')
        return {**run(self.get(c,rid)),'prior_report':rid}
    def run_composita105(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report105(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['demonstratio']['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_composita105(self):
        result=self.verify_synthesis102();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._report105(c,s),'synthesis replay mismatch');seen.add(rid)
                for item in r['demonstratio']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'composita105_reports':len(seen),'composita105_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=CompositaWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,()),(w.run_composita105,())]:
            q=action('main',h,*args);h=q['head']
        w=CompositaWorld(path);repeat=w.run_composita105('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_composita105()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
