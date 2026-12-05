"""Persist fixed recovery, theorem and comparison reports in NIDUS."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from resolutio_multiscala.campaign import ResolutionWorld,REPORT as R96
from surrogatus_hybridus.campaign import REPORT as R93
from deeptech_veritas.campaign import REPORT as R90
from recuperatio_scientifica import engine as rec
from theoremata import engine as th
from . import engine as exp
REPORT='campaign99:report'

def run(reports=None):
    return {'schema':'crucis.campaign.v1','recuperatio':rec.run(reports),'theoremata':th.run(),'experimentum':exp.run(),'physical_validation':False}

class CrucisWorld(ResolutionWorld):
    def _crucis_report(self,c,s):
        refs={n:s['entities'].get(k) for n,k in ((90,R90),(93,R93),(96,R96))}
        require(all(refs.values()),'prior reports required')
        reports={n:self.get(c,rid) for n,rid in refs.items()}
        r=run(reports)
        require(all(x['reproduced'] for x in r['recuperatio']['cases']),'residue replay mismatch')
        return {**r,'prior_reports':{str(n):rid for n,rid in refs.items()}}
    def run_crucis(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._crucis_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in r['experimentum']['residues']:
                s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_crucis(self):
        result=self.verify_resolution();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==self._crucis_report(c,s),'crucis replay mismatch');seen.add(rid)
                for item in r['experimentum']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'crucis_reports':len(seen),'crucis_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=CrucisWorld(path);h=w.init(10)
        for action,args in [(w.advance,('seed',)),(w.advance,('extend',)),(w.run_graph,()),(w.run_substrates,()),(w.run_twin,()),(w.run_hybrid,()),(w.run_resolution,()),(w.run_crucis,())]:
            q=action('main',h,*args);h=q['head']
        w=CrucisWorld(path);repeat=w.run_crucis('main',h)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_crucis()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
