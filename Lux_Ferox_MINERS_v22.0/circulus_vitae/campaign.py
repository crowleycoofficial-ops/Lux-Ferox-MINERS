"""Lot 165: deterministic offline report and NIDUS persistence."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from circularitas.campaign import OrganumIndustrialeWorld,REPORT as R162,run as prior_run
from autocorrectio.engine import digest
from durabilitas.engine import run as durability
from reparabilitas.engine import run as repair
from .engine import run as lifecycle
REPORT='campaign165:report'
RESIDUES=['Calendar-age thresholds and energy degradation are hypothetical, not measured lifetime or reliability.','Module replacement assumes qualification and compatible interfaces; removed components are retained without recovery credit.','Cost and service ledger omits embodied energy, taxes, labor, salvage and actual downtime evidence; no physical validation.']
@lru_cache(maxsize=1)
def _serialized():
    return json.dumps({'schema':'vita.campaign165.v1','prior_sha256':digest(prior_run()),'durabilitas':durability(),'reparabilitas':repair(),'circulus_vitae':lifecycle(),'residues':RESIDUES,'physical_validation':False,'actual_approval':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class VitaWorld(OrganumIndustrialeWorld):
    def _report165(self,cx,s):
        rid=s['entities'].get(R162);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report162(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
    def run_vita165(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report165(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_vita165(self):
        result=self.verify_organum162();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report165(cx,s),'replay mismatch');seen.add(rid)
                for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'vita165_reports':len(seen),'vita165_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=VitaWorld(path);head=w.init(31)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147','run_epistemologia150','run_praxis153','run_realisatio156','run_industrialisatio159','run_organum162','run_vita165')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=VitaWorld(path);repeat=w.run_vita165('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_vita165()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
