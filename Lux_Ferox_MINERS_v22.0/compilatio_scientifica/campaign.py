"""Fixed local campaign, referencing existing verified ACTUM assets."""
import json,tempfile
from pathlib import Path
from fractions import Fraction as F
from nidus_ferox.engine import require,sha,branch_name
from calculus_veritas.campaign import ActumWorld,CERT
from memoria_persistens.engine import slot
from graphus_computationalis import engine as graph
from factorizatio import engine as fact
from . import engine as comp
PREFIX='campaign84:'; REPORT=PREFIX+'report'; GRAPH=PREFIX+'shared_graph'
RESIDUES=[{'kind':'FIXED_DAG_ONLY','note':'No general compiler, arbitrary workloads or distributed execution.'},{'kind':'UNCHANGED_DEPTH','note':'Sharing lowers operation count but not dependency depth.'},{'kind':'ALTERNATIVE_BASELINE','note':'Exact exponentiation is a competing baseline; timing excludes physical validation.'}]

def run():
    return {'schema':'compilatio.campaign.v1','graphus':graph.run(),'factorizatio':fact.run(),'compilatio':comp.run(),'residues':RESIDUES,'physical_validation':False}

class GraphWorld(ActumWorld):
    def _graph_report(self,c,s):
        require(self._check(c,s)['complete_count']==2,'complete ACTUM corpus required')
        g=graph.build('shared');r=run(); deps=[]
        for row in r['compilatio']['outputs']:
            a=s['entities'][slot(row['method'],row['n'])]; b=s['entities'][CERT+row['domain']]
            asset,cert=self.get(c,a),self.get(c,b)
            require(F(row['value'])==F(asset['value'])*cert['state_scale'],'ACTUM mismatch')
            require(row['unit']==cert['unit'] and F(row['time_s'])==graph.H*row['n']*cert['time_scale_s'],'coordinate mismatch')
            deps.append({'asset':a,'certificate':b,'domain':row['domain'],'method':row['method'],'n':row['n']})
        return g,{**r,'graph':sha(g),'actum_dependencies':deps}
    def run_graph(self,branch,expected):
        branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            g,r=self._graph_report(c,s)
            if REPORT in s['entities']:
                rid=s['entities'][REPORT];require(self.get(c,rid)==r and self.get(c,s['entities'][GRAPH])==g,'replay mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            s['entities'][GRAPH]=self.put(c,g);rid=self.put(c,r);s['entities'][REPORT]=rid
            for item in RESIDUES:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}
    def verify_graph(self):
        result=self.verify_actum();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid); require((REPORT in s['entities'])==(GRAPH in s['entities']),'missing graph/report')
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];g,r=self._graph_report(c,s)
                require(self.get(c,rid)==r and self.get(c,s['entities'][GRAPH])==g,'graph replay mismatch');seen.add(rid)
                for item in RESIDUES:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'graph_reports':len(seen),'graph_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        w=GraphWorld(Path(d)/'world.db');g=w.init(10);a=w.advance('main',g,'seed');b=w.advance('main',a['head'],'extend');r=w.run_graph('main',b['head']);repeat=w.run_graph('main',r['head'])
        return {'receipt':r,'repeat':repeat,'report':w.inspect(r['report']),'integrity':w.verify_graph()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
