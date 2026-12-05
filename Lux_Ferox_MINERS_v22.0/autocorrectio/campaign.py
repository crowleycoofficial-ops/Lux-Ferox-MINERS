"""Lot 147 report, persistence and replay on the existing NIDUS chain."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from memoria_adaptiva.campaign import MetaWorld,REPORT as R144
from introspectio.engine import audit
from metaheuristica.engine import heldout,compare
from .engine import corrections
ROOT=Path(__file__).resolve().parents[1]
REPORT='campaign147:report'
@lru_cache(maxsize=1)
def _serialized():
    train=json.loads((ROOT/'memoria_adaptiva/BENCHMARK_OFFLINE.json').read_text())['rows'];test=heldout()
    return json.dumps({'schema':'reflexiva.campaign147.v1','introspectio':{'historical':audit(train),'heldout':audit(test)},'metaheuristica':compare(train,test),'autocorrectio':corrections(test)},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class ReflexWorld(MetaWorld):
    def _report147(self,cx,s):
        rid=s['entities'].get(R144);require(rid is not None,'prior report missing');previous=self.get(cx,rid);require(previous==self._report144(cx,s),'prior report mismatch');require(previous['memoria_adaptiva']['rows']==json.loads((ROOT/'memoria_adaptiva/BENCHMARK_OFFLINE.json').read_text())['rows'],'historical scores mismatch');return {**run(),'prior_report':rid}
    def run_reflexiva147(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report147(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['autocorrectio']['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_reflexiva147(self):
        result=self.verify_metacognitio144();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report147(cx,s),'replay mismatch');seen.add(rid)
                for item in r['autocorrectio']['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'reflexiva147_reports':len(seen),'reflexiva147_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=ReflexWorld(path);head=w.init(25)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=ReflexWorld(path);repeat=w.run_reflexiva147('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_reflexiva147()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
