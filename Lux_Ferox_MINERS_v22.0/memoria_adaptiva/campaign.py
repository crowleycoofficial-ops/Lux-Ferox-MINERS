"""Lot 144 report, persistence and replay on the existing NIDUS chain."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from plasticitas_epistemica.campaign import PlasticWorld,REPORT as R141
from calibratio.engine import run as cal
from deviatio.engine import run as dev
from .engine import run as mem
REPORT='campaign144:report'
@lru_cache(maxsize=1)
def _serialized():return json.dumps({'schema':'metacognitio.campaign144.v1','calibratio':cal(),'deviatio':dev(),'memoria_adaptiva':mem(),'human_validation':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class MetaWorld(PlasticWorld):
    def _report144(self,cx,s):
        rid=s['entities'].get(R141);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report141(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
    def run_metacognitio144(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report144(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['memoria_adaptiva']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_metacognitio144(self):
        result=self.verify_plasticitas141();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report144(cx,s),'replay mismatch');seen.add(rid)
                for item in r['memoria_adaptiva']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'metacognitio144_reports':len(seen),'metacognitio144_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=MetaWorld(path);head=w.init(24)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=MetaWorld(path);repeat=w.run_metacognitio144('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_metacognitio144()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
