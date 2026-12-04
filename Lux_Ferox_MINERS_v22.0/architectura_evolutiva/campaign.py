"""Lot 171: deterministic offline report and NIDUS persistence."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from obsolescentia.campaign import EvolutioWorld,REPORT as R168,run as prior_run
from autocorrectio.engine import digest
from decompositio_functionalis.engine import run as interfaces
from recompositio.engine import run as upgrades
from .engine import run as obsolescence
REPORT='campaign171:report'
RESIDUES=['Fixed partition counts do not measure actual interface complexity or qualification.','One-year independent event comparisons are not lifecycle forecasts; acquisition cost is excluded from incremental costs.','Finer modularity is not always preferable: simultaneous upgrades have intervention overhead. Retired mass is not verified recycling.']
@lru_cache(maxsize=1)
def _serialized():
    return json.dumps({'schema':'architectura.campaign171.v1','prior_sha256':digest(prior_run()),'decompositio_functionalis':interfaces(),'recompositio':upgrades(),'architectura_evolutiva':obsolescence(),'residues':RESIDUES,'physical_validation':False,'actual_approval':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class ArchitecturaWorld(EvolutioWorld):
    def _report171(self,cx,s):
        rid=s['entities'].get(R168);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report168(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
    def run_architectura171(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report171(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_architectura171(self):
        result=self.verify_evolutio168();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report171(cx,s),'replay mismatch');seen.add(rid)
                for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'architectura171_reports':len(seen),'architectura171_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=ArchitecturaWorld(path);head=w.init(33)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147','run_epistemologia150','run_praxis153','run_realisatio156','run_industrialisatio159','run_organum162','run_vita165','run_evolutio168','run_architectura171')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=ArchitecturaWorld(path);repeat=w.run_architectura171('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_architectura171()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
