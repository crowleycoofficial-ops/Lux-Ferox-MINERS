"""Fixed local NIDUS campaign; no networking or arbitrary workloads."""
import json,tempfile
from pathlib import Path
from nidus_ferox.engine import require,sha,branch_name
from calculus_communis.campaign import CalculusWorld
from memoria_persistens import engine as mem
from isomorphia_formalis import engine as iso
from . import engine as ver
SEED=(0,8); EXTEND=(16,32); REJECT=mem.PREFIX+'rejected'; REPORT=mem.PREFIX+'report'; CERT=mem.PREFIX+'certificate:'
RESIDUES=[{'kind':'DISCRETE_ONLY','note':'Exact discrete arithmetic, not continuous or physical validation.'},{'kind':'REJECTED_MAPPING','note':'Quadratic normalized RHS is not the fixed linear class.'},{'kind':'LOCAL_ONLY','note':'SQLite persistence and hashes; no signatures, ZK proofs, remote execution or distributed consensus.'}]

class ActumWorld(CalculusWorld):
    def _assets(self,c,s):
        return {k:self.get(c,v) for k,v in s['entities'].items() if k.startswith(mem.PREFIX) and k not in (REPORT,) and not k.startswith(CERT)}
    def _check(self,c,s):
        assets=self._assets(c,s); receipts=[]; complete=[]; stages=[]
        for m in mem.METHODS:
            parent=None; missing=False; ns=[]
            for n in mem.CHECKPOINTS:
                k=mem.slot(m,n)
                if k not in assets:missing=True;continue
                require(not missing,'checkpoint gap');a=assets[k];require(a['method']==m and a['n']==n,'slot mismatch')
                receipts.append(ver.verify_checkpoint(a,parent));parent=a;ns.append(n)
                if n==32:complete.append(a)
            stages.append(tuple(ns))
        require(stages[0]==stages[1] and stages[0] in ((),SEED,SEED+EXTEND),'invalid stage')
        expected_keys={mem.slot(m,n) for m in mem.METHODS for n in stages[0]}
        require(set(assets)==expected_keys|({REJECT} if stages[0] else set()),'asset set mismatch')
        if REJECT in assets:require(assets[REJECT]==mem.rejection(),'rejection mismatch')
        certs=[]
        expected_cert={CERT+n for n in iso.DOMAINS} if complete else set()
        require({k for k in s['entities'] if k.startswith(CERT)}==expected_cert,'certificate set mismatch')
        if complete:
            for n in iso.DOMAINS:
                a=self.get(c,s['entities'][CERT+n]);require(a['domain']==n,'certificate slot mismatch');ver.verify_certificate(a);certs.append(a)
        checks=[row for a in complete for row in ver.physical_checks(a,certs)]
        return {'checkpoint_count':len(receipts),'partial_count':len(receipts)-len(complete),'complete_count':len(complete),'rejected_count':int(REJECT in assets),'certificate_count':len(certs),'receipts':receipts,'physical_coordinate_checks':checks,'checkpoint_updates':sum(a['updates'] for a in assets.values() if a['schema']=='actum.decay.v1'),'physical_validation':False}
    def advance(self,branch,expected,stage):
        require(stage in ('seed','extend'),'unknown fixed stage');branch=branch_name(branch)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale head')
            prior=self._check(c,s); count=prior['checkpoint_count']; target=4 if stage=='seed' else 8
            if count>=target:return {'head':expected,'reused':True,'new_checkpoints':0,'recurrence_updates':0}
            require(count==(0 if stage=='seed' else 4),'seed required');require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
            updates=0
            for m in mem.METHODS:
                parent=None if stage=='seed' else self.get(c,s['entities'][mem.slot(m,8)])
                for n in (SEED if stage=='seed' else EXTEND):
                    a=mem.checkpoint(m,n,parent);ver.verify_checkpoint(a,parent);s['entities'][mem.slot(m,n)]=self.put(c,a);updates+=a['updates'];parent=a
            if stage=='seed':s['entities'][REJECT]=self.put(c,mem.rejection())
            else:
                for n in iso.DOMAINS:s['entities'][CERT+n]=self.put(c,iso.certificate(n))
                r={'schema':'actum.campaign.v1',**self._check(c,s),'residues':RESIDUES}
                rid=self.put(c,r);s['entities'][REPORT]=rid
                for item in RESIDUES:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'reused':False,'new_checkpoints':4,'recurrence_updates':updates}
    def catalogue(self,branch='main'):
        _,s=self.head(branch)
        with self.conn() as c:
            self._check(c,s)
            return [{'slot':k,'id':v,'object':self.get(c,v)} for k,v in sorted(s['entities'].items()) if k.startswith(mem.PREFIX) and k!=REPORT]
    def verify_actum(self):
        result=self.verify_calculus(); reports=set(); assets=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid);r=self._check(c,s)
                assets.update(v for k,v in s['entities'].items() if k.startswith(mem.PREFIX) and k!=REPORT)
                require((REPORT in s['entities'])==(r['complete_count']==2),'report presence mismatch')
                if REPORT in s['entities']:
                    rid=s['entities'][REPORT];require(self.get(c,rid)=={'schema':'actum.campaign.v1',**r,'residues':RESIDUES},'report mismatch');reports.add(rid)
                    for item in RESIDUES:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'actum_assets':len(assets),'actum_reports':len(reports),'actum_replay':'PASS'}

def demo():
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'world.db';w=ActumWorld(p);g=w.init(10);a=w.advance('main',g,'seed');w.fork('checkpoint8',a['head'])
        w=ActumWorld(p);b=w.advance('main',a['head'],'extend');again=w.advance('main',b['head'],'extend');_,s=w.head()
        return {'seed':a,'after_reopen':b,'repeat':again,'checkpoint_branch_assets':len(w.catalogue('checkpoint8')),'catalogue':w.catalogue(),'report':w.inspect(s['entities'][REPORT]),'integrity':w.verify_actum()}
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
