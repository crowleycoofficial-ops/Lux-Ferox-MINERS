"""Lot 159: deterministic offline report and NIDUS persistence."""
import json,tempfile
from pathlib import Path
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from utilitas.campaign import RealisatioWorld,REPORT as R156,run as prior_run
from autocorrectio.engine import digest
from catena_industrialis.engine import run as catena
from fabricabilitas.engine import run as fabrication
from .engine import run as scale
REPORT='campaign159:report'
RESIDUES=['Shared upstream outage defeats fictional route diversification.','Indeterminate measurements require quarantine; recovery candidates are not proven recycling.','Annual schedules and nominal unit costs do not establish actual demand or industrial readiness.']
@lru_cache(maxsize=1)
def _serialized():
    return json.dumps({'schema':'industrialisatio.campaign159.v1','prior_sha256':digest(prior_run()),'catena_industrialis':catena(),'fabricabilitas':fabrication(),'scalabilitas':scale(),'residues':RESIDUES,'physical_validation':False,'actual_approval':False},sort_keys=True,allow_nan=False)
def run():return json.loads(_serialized())
class IndustrialisatioWorld(RealisatioWorld):
    def _report159(self,cx,s):
        rid=s['entities'].get(R156);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report156(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
    def run_industrialisatio159(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as cx:
            cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report159(cx,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
            for item in r['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_industrialisatio159(self):
        result=self.verify_realisatio156();seen=set();_serialized.cache_clear()
        with self.conn() as cx:
            for (sid,) in cx.execute('SELECT id FROM states'):
                s=self.state(cx,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report159(cx,s),'replay mismatch');seen.add(rid)
                for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'industrialisatio159_reports':len(seen),'industrialisatio159_replay':'PASS'}
def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=IndustrialisatioWorld(path);head=w.init(29)
        for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in ('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147','run_epistemologia150','run_praxis153','run_realisatio156','run_industrialisatio159')]:
            q=getattr(w,name)('main',head,*args);head=q['head']
        w=IndustrialisatioWorld(path);repeat=w.run_industrialisatio159('main',head)
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_industrialisatio159()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
