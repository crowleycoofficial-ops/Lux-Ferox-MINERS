import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from oeconomia_computationalis.campaign import FidelityWorld
from memoria_computationalis import engine as mem
from isomorphia import engine as iso
from . import engine as calc
P={'suite':'fixed_calculus_v1'}

def run():
    reports={'memoria_computationalis':mem.run(),'isomorphia':iso.run(),'calculus_communis':calc.run()}
    return {'schema':'calculus_campaign.report.v1',**reports,'physical_validation':False,'residues':[r for v in reports.values() for r in v['residues']]}

class CalculusWorld(FidelityWorld):
    def run_calculus(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid suite');branch=branch_name(branch);slot='campaign81:'+sha(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            if slot in s['entities']:
                rid=s['entities'][slot];require(self.get(c,rid)==run(),'report mismatch');return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            r=run();rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_calculus(self):
        result=self.verify_fidelity();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign81:'):continue
                    r=self.get(c,rid);require(slot=='campaign81:'+sha(P) and sha(r)==rid,'report mismatch')
                    if rid not in seen:require(r==run(),'replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'campaign81_reports':len(seen),'campaign81_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        w=CalculusWorld(Path(d)/'world.db');g=w.init(10);r=w.run_calculus('main',g,P);again=w.run_calculus('main',r['head'],P)
        return {'receipt':r,'repeat':again,'report':w.inspect(r['report']),'integrity':w.verify_calculus()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
