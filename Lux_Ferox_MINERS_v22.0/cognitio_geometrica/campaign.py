import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from palaeosynthesis.campaign import PalaeoWorld
from palaeosynthesis.engine import run as previous
from convergentia import engine as conv
from affordantia import engine as aff
from . import engine as geo
P={'suite':'fixed_geometry_v1'}

def run():
    a,b,c=conv.run(),aff.run(),geo.run()
    return {'schema':'geometry_campaign.report.v1','previous_sha256':sha(previous()),'convergentia':a,'affordantia':b,'cognitio_geometrica':c,'historical_validation':False,'residues':a['residues']+b['residues']+c['residues']}

class GeometryWorld(PalaeoWorld):
    def run_geometry(self,branch,expected,p):
        require(type(p) is dict and p==P,'invalid suite');branch=branch_name(branch);slot='campaign60:'+sha(p)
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
    def verify_geometry(self):
        result=self.verify_palaeo();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('campaign60:'):continue
                    r=self.get(c,rid);require(slot=='campaign60:'+sha(P) and sha(r)==rid,'report mismatch')
                    if rid not in seen:require(r==run(),'replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'campaign60_reports':len(seen),'campaign60_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        w=GeometryWorld(Path(d)/'world.db');g=w.init(10);r=w.run_geometry('main',g,P);again=w.run_geometry('main',r['head'],P)
        return {'receipt':r,'repeat':again,'report':w.inspect(r['report']),'integrity':w.verify_geometry()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
