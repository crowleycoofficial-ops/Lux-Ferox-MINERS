"""Fixed local comparison linked to the prior graph report."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from compilatio_scientifica.campaign import GraphWorld,REPORT as PRIOR
from substrata import engine as sub
from computatio_heterogenea import engine as het
from . import engine as fru
REPORT='campaign87:report'
RESIDUES=[{'kind':'HARDWARE_NOT_TESTED','note':'No GPU, photonic, analog, neuromorphic, quantum or molecular hardware tested.'},{'kind':'ENERGY_UNMEASURED','note':'Power assumptions are illustrative, not measurements.'},{'kind':'QUANTIZATION_ERROR','note':'Fixed-point arithmetic can exceed the illustrative tolerance.'},{'kind':'WORKLOAD_SCOPE','note':'Only fixed scalar decay; no hardware-wide performance claims.'}]

def run():
    return {'schema':'frugalitas.campaign.v1','substrata':sub.run(),'heterogenea':het.run(),'frugalitas':fru.run(),'residues':RESIDUES,'physical_validation':False}

class SubstrateWorld(GraphWorld):
    def _substrate_report(self,c,s):
        require(PRIOR in s['entities'],'lot84 report required')
        rid=s['entities'][PRIOR];prior=self.get(c,rid)
        r=run();old=prior['compilatio']['outputs']
        for row in r['heterogenea']['results']:
            require(len(old)==len(row['outputs']),'length mismatch')
            for a,b in zip(old,row['outputs']):
                require(a['value']==b['exact_reference'] and all(a[k]==b[k] for k in ('domain','method','n','unit','time_s')),'reference mismatch')
        return {**r,'lot84_report':rid}
    def run_substrates(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            r=self._substrate_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in RESIDUES:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_substrates(self):
        result=self.verify_graph();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];require(self.get(c,rid)==self._substrate_report(c,s),'substrate replay mismatch');seen.add(rid)
                for item in RESIDUES:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'substrate_reports':len(seen),'substrate_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'world.db';w=SubstrateWorld(path);g=w.init(10);a=w.advance('main',g,'seed');b=w.advance('main',a['head'],'extend');r=w.run_graph('main',b['head']);q=w.run_substrates('main',r['head']);w=SubstrateWorld(path);repeat=w.run_substrates('main',q['head'])
        return {'receipt':q,'repeat':repeat,'report':w.inspect(q['report']),'integrity':w.verify_substrates()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
