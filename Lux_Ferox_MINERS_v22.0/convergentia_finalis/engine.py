"""Lot 208: closed, offline replay catalogue; no arbitrary imports or hardware actions."""
from importlib import import_module
from itertools import product, combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
import json
from nidus_ferox.engine import sha, require, branch_name
from resilientia_systemica.campaign import StabilitasWorld, REPORT as PRIOR
from integratio_systemica.campaign import REPORT as R174

ROOT=Path(__file__).resolve().parents[1]
GROUPS=(
('interoperabilitas','interdependentia','integratio_systemica'),
('couplatio','stabilitas','resilientia_systemica'),
('observabilitas_systemica','diagnostica_systemica','adaptatio_systemica'),
('prognostica_materialis','therapeutica_technica','autonomia_materialis'),
('metrologia_experimentalis','incertitudo_experimentalis','validatio_empirica'),
('designatio_experimenti','laboratorium_automatum','experimentatio_automata'),
('conceptio_generativa','optimizatio_multiobjectiva','generatio_technologica'),
('processus_fabrilis','assemblatio','fabricatio_integrata'),
('logistica_materialis','orchestratio_officinarum','synchronia_fabrilis'),
('scalabilitas_fabrilis','capacitas_productiva','industrialisatio_systemica'),
('circulatio_materiae','symbiosis_energetica','metabolismus_industrialis'),
('inventio_scientifica','circuitus_epistemicus','autonomia_scientifica'))
CATALOG={172+3*i+j:m for i,g in enumerate(GROUPS) for j,m in enumerate(g)}
REPORT='campaign208:report'
RESIDUES=('Benchmarks are synthetic and do not establish physical qualification.','Content addressing and deterministic replay do not authenticate external evidence.','Offline integration does not deploy miners, laboratories, or industrial control.')

def normal(x):return json.loads(json.dumps(x,sort_keys=True,allow_nan=False))
def compute(lot):
    require(type(lot) is int and lot in CATALOG,'unknown lot')
    m=import_module(CATALOG[lot]+'.engine')
    if lot==190:
        cs=m.generate(); return dict(catalog=dict(fans=m.FANS,controllers=m.CONTROLLERS,housings=m.HOUSINGS),compatible_count=sum(c['compatible'] for c in cs),concepts=cs,synthetic=True)
    if lot==191:
        from conceptio_generativa.engine import generate
        return dict(fronts={str(d):m.pareto([c for c in generate() if c['compatible']],d) for d in (60,120,180)},synthetic=True)
    if lot==192:return dict(profiles=m.PROFILES,scenarios=m.run(),synthetic=True)
    if lot in (193,194):
        from conceptio_generativa.engine import generate
        from processus_fabrilis.engine import plans
        from fabricatio_integrata.engine import ALL
        return [p if lot==193 else dict(concept_id=c['id'],route=p['route'],**m.schedule(m.operations(c,p),ALL)) for c in generate() for p in plans(c)]
    if lot==196:
        from synchronia_fabrilis.engine import STOCKS,ORDERS,evaluate,PROFILES,SKILLS
        from processus_fabrilis.engine import plans
        with TemporaryDirectory() as d:
            l=m.Ledger(Path(d)/'stock.db');l.seed(STOCKS['tight']); rows=[dict(state='initial',stock=l.inventory())]
            need=evaluate([plans(c)[1] for c in ORDERS.values()],STOCKS['tight'],PROFILES['equipped'],SKILLS,150,200)['needs']
            rows.append(dict(state=l.reserve('a',need),stock=l.inventory()));rows.append(dict(state=l.reserve('b',{'raw_g':22}),stock=l.inventory()));rows.append(dict(state=l.finish('a','released'),stock=l.inventory()));return rows
    if lot==197:
        from synchronia_fabrilis.engine import ORDERS,evaluate,STOCKS,PROFILES,SKILLS
        from processus_fabrilis.engine import plans
        return {profile:evaluate([plans(c)[index] for c in ORDERS.values()],STOCKS['ample'],PROFILES[profile],SKILLS,150,200) for profile,index in [('equipped',1),('no_precision',0)]}
    if lot==200:
        return [dict(profile=name,horizon=h,**m.choose(8,cap,h,16000,500)) for name,cap in [('base',m.BASE),('double_forming',{**m.BASE,'forming_station':2}),('precision',{**m.BASE,'precision_station':1}),('double_test',{**m.BASE,'testbench':2})] for h in (180,360)]
    if lot==202:return [m.balance(p,g,n,r,q) for p,(g,n),q,r in product((0,375,1125),((1875,1500),(1667,1500)),(False,True),(False,True)) if not r or q]
    if lot==203:return [m.heat_balance(p,d,t,55,r) for p,d,t,r in product((60,90,270),(60,180),(40,65,80),(False,True))]
    if lot in (205,206):
        from designatio_experimenti.engine import HYPOTHESES as H,EXPERIMENTS as E
        avail=(tuple(E),('idle','low','reference')); budgets=((2,2,3),(4,3,8))
        if lot==205:return dict(catalog=m.catalog(),cases=[m.gaps(h,b,a) for n in range(2,5) for h in combinations(H,n) for b in budgets for a in avail])
        return dict(sessions=[m.session(h,b,a) for h,b,a in product(H,budgets,avail)],external_reviews=[m.external_review(H,'high',y,2,i) for y,i in product((20,40,80,90,999),(False,True))])
    return m.run()

def replay(lot):
    actual=normal(compute(lot)); expected=json.loads((ROOT/CATALOG[lot]/'BENCHMARK_OFFLINE.json').read_text(encoding='utf-8'))
    require(sha(actual)==sha(expected),'benchmark mismatch: '+str(lot))
    return {'schema':'convergentia.benchmark.v1','lot':lot,'module':CATALOG[lot],'benchmark':actual,'physical_validation':False,'actual_approval':False}

def replay_all():return [replay(n) for n in CATALOG]

class MagnumWorld(StabilitasWorld):
    def _anchor(self,c,s):
        rid=s['entities'].get(PRIOR);require(rid is not None,'campaign177 required');require(self.get(c,rid)==self._report177(c,s),'campaign177 mismatch');return rid
    def run_convergentia208(self,branch,expected):
        branch=branch_name(branch); records=replay_all()
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected);require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            anchor=self._anchor(c,s); ids=[sha(r) for r in records]; report=dict(schema='convergentia208.v1',prior_report=anchor,benchmarks=ids,residues=list(RESIDUES),physical_validation=False,actual_approval=False)
            rid=sha(report)
            if REPORT in s['entities']:
                require(s['entities'][REPORT]==rid and self.get(c,rid)==report,'report mismatch')
                for n,r,k in zip(CATALOG,records,ids):require(s['entities'].get(f'campaign208:lot{n}')==k and self.get(c,k)==r,'benchmark mismatch')
                for item in RESIDUES:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
                return dict(head=expected,report=rid,reused=True,cost_units=0)
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            for n,r in zip(CATALOG,records):s['entities'][f'campaign208:lot{n}']=self.put(c,r)
            s['entities'][REPORT]=self.put(c,report)
            for item in RESIDUES:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return dict(head=head,report=rid,reused=False,cost_units=1)
    def verify_convergentia208(self,verify_history=True):
        base=self.verify_stabilitas177() if verify_history else self.verify();records=replay_all();ids=[sha(r) for r in records];seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                if REPORT not in s['entities']:continue
                rid=s['entities'][REPORT];r=self.get(c,rid);require(r==dict(schema='convergentia208.v1',prior_report=self._anchor(c,s),benchmarks=ids,residues=list(RESIDUES),physical_validation=False,actual_approval=False),'report mismatch');seen.add(rid)
                for n,obj,k in zip(CATALOG,records,ids):require(s['entities'].get(f'campaign208:lot{n}')==k and self.get(c,k)==obj,'benchmark mismatch')
                for item in RESIDUES:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**base,'reports208':len(seen),'benchmarks208':len(ids) if seen else 0,'replay208':'PASS' if seen else 'NO_REPORT','historical_semantic_replay':verify_history}
