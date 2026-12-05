"""Lot 162: deterministic offline report and NIDUS persistence."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from scalabilitas.campaign import IndustrialisatioWorld,REPORT as R159,run as prior_run
from autocorrectio.engine import digest
from fluxus_industrialis.engine import run as flux
from fidelitas_industrialis.engine import run as reliability
from .engine import run as circular
REPORT='campaign162:report'
RESIDUES=['Fixed receipts do not imply reduced purchasing when recovered material replaces virgin consumption.','Prescribed maintenance calendars do not establish failure probabilities or real reliability.','Hypothetical recycling qualification is not physical validation; quarantine and rejected qualification stay out of production.']
@lru_cache(maxsize=1)
def _serialized():
    f=flux()
    return json.dumps({'schema':'organum.campaign162.v1','prior_sha256':digest(prior_run()),'fluxus_industrialis':f,'fidelitas_industrialis':reliability(),'circularitas':circular(f['rows']),'residues':RESIDUES,'physical_validation':False,'actual_approval':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class OrganumIndustrialeWorld(IndustrialisatioWorld):
    def _report162(self,cx,s):
        rid=s['entities'].get(R159);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report159(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
    def run_organum162(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report162(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_organum162(self):
        result=self.verify_industrialisatio159();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report162(cx,s),'replay mismatch');seen.add(rid)
                for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'organum162_reports':len(seen),'organum162_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=OrganumIndustrialeWorld(path);head=w.init(30)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147','run_epistemologia150','run_praxis153','run_realisatio156','run_industrialisatio159','run_organum162')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=OrganumIndustrialeWorld(path);repeat=w.run_organum162('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_organum162()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
