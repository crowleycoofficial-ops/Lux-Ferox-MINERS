"""Persist corpus metadata, curated provenance and the fixed thermal deduction."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from experimentum_crucis.campaign import CrucisWorld,REPORT as R99
from corpus_scientificum import engine as corpus
from nexus_epistemicus import engine as nexus
from . import engine as emergence
REPORT='campaign102:report'
def run(prior=None):
    return {'schema':'synthesis.campaign102.v1','corpus':corpus.run(),'nexus':nexus.run(prior),'emergentia':emergence.run(),'physical_validation':False}
class SynthesisWorld(CrucisWorld):
    def _report102(self,c,s):
        rid=s['entities'].get(R99);require(rid is not None,'prior report missing')
        return {**run(self.get(c,rid)),'prior_report':rid}
    def run_synthesis102(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._report102(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['emergentia']['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_synthesis102(self):
        result=self.verify_crucis();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._report102(c,s),'synthesis replay mismatch');seen.add(rid)
                for item in r['emergentia']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'synthesis102_reports':len(seen),'synthesis102_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=SynthesisWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,()),(w.run_synthesis102,())]:
            q=action('main',h,*args);h=q['head']
        w=SynthesisWorld(path);repeat=w.run_synthesis102('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_synthesis102()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
