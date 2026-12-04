"""Check spatial and temporal discretization separately, on fixed abstract specimens."""
import numpy as np
from morphospatia.engine import A,spectrum
from morphostasis.engine import simulate,D
from nidus_ferox.engine import require,sha,branch_name
MODEL='spatial_veritas.refinement.v1'
P={'suite':'fixed_spatial_refinement_v1'}
def validate(p):
    require(type(p) is dict and p==P,'invalid fixed suite')
    return dict(p)

def continuum_spectrum():
    return [{'mode':k,'q':k*k,'growth':float(max(np.linalg.eigvals(A-np.diag(D)*k*k).real))}
            for k in range(13)]

def compare(a,b):
    require(a['profile']==b['profile'] and a['nonlinear']==b['nonlinear'],'incompatible specimens')
    x,y=np.asarray(a['final']),np.asarray(b['final'])
    require(y.shape[1]%x.shape[1]==0,'non-nested grids')
    return float(np.max(np.abs(x-y[:,::y.shape[1]//x.shape[1]])))

def run(p):
    p=validate(p)
    spectra={str(n):spectrum(n,D) for n in (24,48,96)}
    spectra['continuum']=continuum_spectrum()
    rows=[]
    for profile in ('mode2','mode4'):
        a,b,c,d=[simulate(profile,n,h) for n,h in ((24,.02),(24,.01),(48,.01),(48,.005))]
        rows.append({'profile':profile,'runs':[a,b,c,d],
                     'time_error_24':compare(a,b),'time_error_48':compare(c,d),
                     'space_difference_at_dt_001':compare(b,c)})
    growth={k:s[4]['growth'] for k,s in spectra.items()}
    require(growth['24']>0 and growth['96']<0 and growth['continuum']<0,'expected sign reversal missing')
    return {'schema':'spatial_veritas.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
        'spectra':spectra,'comparisons':rows,'metrics':{'experiments':8,'mode4_growth':growth,
        'continuum_unstable_modes':[s['mode'] for s in spectra['continuum'] if s['growth']>0]},
        'residues':[{'kind':'GRID_INDUCED_LINEAR_INSTABILITY','mode':4,'growth':growth},
                    {'kind':'SCOPE','note':'96-cell spectrum only; nonlinear time integration at 24 and 48 cells. Linear continuum sign is not a nonlinear global stability theorem. No physical validation.'}]}


from morphostasis.engine import MorphostasisWorld

class SpatialVeritasWorld(MorphostasisWorld):
    def run_spatial_veritas(self,branch,expected,parameters):
        p=validate(parameters);branch=branch_name(branch);slot='spatial_veritas:'+sha({'model':MODEL,'parameters':p})
        with self.conn() as c:
            s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot];r=self.get(c,rid)
                require(sha(r)==rid and r['parameters']==p and r['model']==MODEL,'stored report mismatch')
                return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+1<=s['budget_total'],'budget exceeded')
        r=run(p)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE')
            require(self.state(c,expected)==s,'state changed')
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            rid=self.put(c,r);s['entities'][slot]=rid
            for item in r['residues']:s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=1;s['parent']=expected;s['tick']+=1;head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':1}

    def verify_spatial_veritas(self):
        result=self.verify_morphostasis();seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('spatial_veritas:'):continue
                    r=self.get(c,rid);require(slot=='spatial_veritas:'+sha({'model':MODEL,'parameters':r['parameters']}),'slot mismatch')
                    if rid not in seen:require(r==run(r['parameters']),'report replay mismatch');seen.add(rid)
                    for item in r['residues']:require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'spatial_veritas_reports':len(seen),'spatial_veritas_replay':'PASS'}
