import copy,tempfile,unittest,sqlite3
from fractions import Fraction as Q
from pathlib import Path
import registry
from concentrator import engine as c
from blast_furnace import engine as f
from refinery import engine as r
from alloy_lab import engine as a
from alloy_lab.demo import demo,ROOT

class AlloyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); e=ROOT/'examples'; self.fd=e/'lot08/declarations.json'; self.rd=e/'lot09/declarations.json'; self.ad=e/'lot10/declarations.json'
        registry.ingest((e/'lot08/demo.batch.json').read_bytes(),self.root/'reg'); self.cp=c.run(self.root/'c',self.root/'reg')['snapshot']; self.fp=f.run(self.cp,self.root/'f',self.fd)['snapshot']; self.rp=r.run(self.fp,self.cp,self.root/'r',self.fd,self.rd)['snapshot']; self.data=f.read(self.rp); self.dec=f.read(self.ad)
    def tearDown(self): self.tmp.cleanup()
    def test_exact_model(self):
        k1=(Q(1),Q(1)); k2=(Q(3),Q(3)); rho=(Q(2),Q(2)); x=Q(1,2)
        self.assertEqual(a.layer_model(k1,k2,rho,rho,x,'series')['conductivity_W_mK'],['3/2']*2)
        self.assertEqual(a.layer_model(k1,k2,rho,rho,x,'parallel')['conductivity_W_mK'],['2']*2)
    def test_interval_order(self): self.assertRaises(ValueError,a.interval,['2','1'])
    def test_positive(self): self.assertRaises(ValueError,a.interval,['0','1'])
    def test_grid(self): self.assertEqual(a.explore(self.data,self.dec)['metrics']['variants'],6)
    def test_no_promotion(self):
        obj=a.explore(self.data,self.dec); self.assertEqual(obj['metrics']['scientifically_validated'],0); self.assertEqual(obj['studies'][0]['maturity'],'T0'); self.assertEqual(obj['isolation'],self.data['isolation'])
    def test_provenance(self):
        obj=a.explore(self.data,self.dec); self.assertEqual(obj['studies'][0]['declaration'],self.dec['studies'][0]); self.assertTrue(obj['studies'][0]['biomimetic_profiles']); self.assertEqual(obj['input_sha256'],f.sha(self.data))
    def test_interface(self):
        obj=a.explore(self.data); self.assertEqual(len(obj['composition_candidates']),1); self.assertEqual(obj['composition_candidates'][0]['edge']['kind'],'INTERFACE_OVERLAP')
    def test_pareto(self):
        obj=a.explore(self.data,self.dec); s=obj['studies'][0]; self.assertTrue(s['pareto_ids']); self.assertTrue(set(s['pareto_ids'])<={v['variant_id'] for v in s['variants'] if not v['failed_constraints']})
    def test_residues(self):
        obj=a.explore(self.data,self.dec); self.assertTrue(any(x['kind']=='model_constraint_failure' for x in obj['terril'])); self.assertTrue(any(x['kind']=='biomimetic_transfer_gap' for x in obj['terril']))
    def test_unknown_reference(self):
        self.dec['studies'][0]['phases'][0]['record_id']='unknown'; self.assertRaises(ValueError,a.explore,self.data,self.dec)
    def test_fraction_duplicate(self):
        self.dec['studies'][0]['fractions']=['1/2','2/4']; self.assertRaises(ValueError,a.explore,self.data,self.dec)
    def test_unknown_topology(self):
        self.dec['studies'][0]['topologies']=['gyroid']; self.assertRaises(ValueError,a.explore,self.data,self.dec)
    def test_replay(self):
        x=a.run(self.rp,self.fp,self.cp,self.root/'a',self.fd,self.rd,self.ad,self.root/'q.db'); y=a.run(self.rp,self.fp,self.cp,self.root/'a',self.fd,self.rd,self.ad,self.root/'q.db'); self.assertEqual(x['snapshot'],y['snapshot']); self.assertEqual(y['outbox_inserted'],0); self.assertTrue(a.verify(x['snapshot'],self.rp,self.fp,self.cp,self.fd,self.rd,self.ad)); Path(self.rp).write_bytes(Path(self.rp).read_bytes()+b' '); self.assertRaises(ValueError,a.run,self.rp,self.fp,self.cp,self.root/'a',self.fd,self.rd,self.ad)
    def test_output_tamper(self):
        x=a.run(self.rp,self.fp,self.cp,self.root/'a',self.fd,self.rd,self.ad); p=Path(x['snapshot']); p.write_bytes(p.read_bytes()+b' '); self.assertFalse(a.verify(p,self.rp,self.fp,self.cp,self.fd,self.rd,self.ad))
    def test_demo(self): self.assertTrue(demo(self.root/'demo')['verified_replay'])
if __name__=='__main__': unittest.main()
