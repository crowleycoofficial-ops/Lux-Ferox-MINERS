"""Lot 177 offline report and optional persistent chain extension."""
import json
from functools import lru_cache
from nidus_ferox.engine import require,sha,branch_name
from integratio_systemica.campaign import IntegratioWorld,REPORT as PRIOR,run as prior_run
from autocorrectio.engine import digest
from couplatio.engine import run as coupling
from stabilitas.engine import run as stability
from .engine import run as resilience
REPORT='campaign177:report'
RESIDUES=['Linear scalar model omits saturation, delay and physical coupling.','Restoration time is prescribed, not estimated.','Common supply failure is deterministic; no reliability probability inferred.']
@lru_cache(maxsize=1)
def serialized():
 return json.dumps({'schema':'stabilitas.campaign177.v1','prior_sha256':digest(prior_run()),'couplatio':coupling(),'stabilitas':stability(),'resilientia_systemica':resilience(),'residues':RESIDUES,'physical_validation':False},sort_keys=True,allow_nan=False)
def run(): return json.loads(serialized())
class StabilitasWorld(IntegratioWorld):
 def _report177(self,cx,s):
  rid=s['entities'].get(PRIOR);require(rid is not None,'prior report missing');require(self.get(cx,rid)==self._report174(cx,s),'prior report mismatch');return {**run(),'prior_report':rid}
 def run_stabilitas177(self,branch,expected):
  branch=branch_name(branch)
  with self.conn() as cx:
   cx.execute('BEGIN IMMEDIATE');s=self.state(cx,expected);require(cx.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head');r=self._report177(cx,s)
   if REPORT in s['entities']:
    rid=s['entities'][REPORT];require(self.get(cx,rid)==r,'replay mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
   require(s['budget_spent']+1<=s['budget_total'],'budget exceeded');rid=self.put(cx,r);s['entities'][REPORT]=rid
   for item in r['residues']:s['terril'].append(self.put(cx,{'schema':'nidus.residue.v1','source':rid,'item':item}))
   s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(cx,branch,expected,s);return {'head':head,'report':rid,'reused':False,'cost_units':1}
 def verify_stabilitas177(self):
  result=self.verify_integratio174();seen=set();serialized.cache_clear()
  with self.conn() as cx:
   for (sid,) in cx.execute('SELECT id FROM states'):
    s=self.state(cx,sid)
    if REPORT not in s['entities']:continue
    rid=s['entities'][REPORT];r=self.get(cx,rid);require(sha(r)==rid and r==self._report177(cx,s),'replay mismatch');seen.add(rid)
    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
  return {**result,'stabilitas177_reports':len(seen),'stabilitas177_replay':'PASS' if seen else 'NO_REPORT'}
if __name__=='__main__':print(json.dumps(run(),indent=2,allow_nan=False))
