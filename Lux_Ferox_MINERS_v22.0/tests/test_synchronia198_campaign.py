import unittest,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from collections import Counter
from logistica_materialis.engine import Ledger
from orchestratio_officinarum.engine import build,schedule,STATIONS
from synchronia_fabrilis.engine import ORDERS,STOCKS,PROFILES,SKILLS,run,select,reserve_plan
from processus_fabrilis.engine import plans
class SynchroniaTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name)/'stock.db'; self.l=Ledger(self.path); self.l.seed({'a':10,'b':5})
    def test_atomic(self):
        before=self.l.inventory(); self.assertEqual(self.l.reserve('x',{'a':5,'b':6}),'insufficient'); self.assertEqual(before,self.l.inventory())
    def test_reserved(self):
        self.assertEqual(self.l.reserve('x',{'a':8}),'reserved'); self.assertEqual(self.l.inventory()['a']['available'],2); self.assertEqual(self.l.reserve('y',{'a':3}),'insufficient')
    def test_idempotence(self):
        self.l.reserve('x',{'a':8}); self.assertEqual(self.l.reserve('x',{'a':8}),'reserved'); self.assertEqual(self.l.inventory()['a']['reserved'],8)
        with self.assertRaises(ValueError): self.l.reserve('x',{'a':7})
    def test_release(self):
        self.l.reserve('x',{'a':8}); self.l.finish('x','released'); self.l.finish('x','released'); self.assertEqual(self.l.inventory()['a']['available'],10)
        with self.assertRaises(ValueError): self.l.finish('x','consumed')
    def test_consume(self):
        self.l.reserve('x',{'a':8}); self.l.finish('x','consumed'); self.l.finish('x','consumed'); self.assertEqual(self.l.inventory()['a'],{'on_hand':2,'reserved':0,'available':2}); self.assertEqual(Ledger(self.path).reserve('x',{'a':8}),'consumed')
    def test_concurrency(self):
        def attempt(i): return Ledger(self.path).reserve(str(i),{'a':6})
        with ThreadPoolExecutor(max_workers=2) as pool: r=list(pool.map(attempt,range(2)))
        self.assertCountEqual(r,['reserved','insufficient']); self.assertEqual(self.l.inventory()['a']['available'],4)
    def test_invalid(self):
        for q in ({},{'a':0},{'a':True},{'a':-1}):
            with self.assertRaises(ValueError): self.l.reserve('x',q)
    def test_missing_skill(self):
        ops=build('A',ORDERS['A'],plans(ORDERS['A'])[0]); self.assertEqual(schedule(ops,STATIONS,SKILLS-{'flow'})['missing'],['testbench'])
    def test_cycle(self):
        ops=[dict(id='x',station='transport',minutes=1,deps=['y']),dict(id='y',station='transport',minutes=1,deps=['x'])]
        with self.assertRaises(ValueError): schedule(ops,STATIONS,SKILLS)
    def test_transfer(self):
        c=ORDERS['A']; ops=build('A',c,plans(c)[0]); self.assertEqual(len(ops),8); self.assertEqual(sum(o['station']=='transport' for o in ops),3)
    def test_benchmark(self):
        r=run(); self.assertEqual(len(r),36); self.assertEqual(Counter(x['status'] for x in r),{'all':5,'partial':19,'none':12})
    def test_all_candidates(self):
        for x in run():
            self.assertEqual(len(x['candidates']),9)
            for r in x['candidates']:
                rows=r['schedule']['timeline']; byid={o['id']:o for o in rows}
                for o in rows:
                    self.assertEqual(o['end']-o['start'],o['minutes']); self.assertTrue(all(byid[d]['end']<=o['start'] for d in o['deps']))
                for a,b in combinations(rows,2):
                    if a['station']==b['station']: self.assertTrue(a['end']<=b['start'] or b['end']<=a['start'])
                if rows: self.assertEqual(max(o['end'] for o in rows),r['schedule']['duration_min'])
                self.assertEqual(r['admissible'],all(v<=STOCKS[x['stock']].get(k,0) for k,v in r['needs'].items()) and r['energy_wh']<=x['energy_limit'] and r['schedule']['status']=='scheduled' and r['schedule']['duration_min']<=x['deadline'])
                self.assertEqual(r['needs'].get('raw_g',0)-r['residue_g'],sum(ORDERS[o]['housing_material_g'] for o in r['selected']))
            good=[r for r in x['candidates'] if r['admissible']]; w=x['winner']; self.assertIn(w,good)
            # Sequential objective filters, independent of the tuple ranking implementation.
            for f,fn in [(lambda r:len(r['selected']),max),(lambda r:r['nominal_flow_m3h'],max),(lambda r:r['energy_wh'],min),(lambda r:r['needs'].get('raw_g',0),min),(lambda r:r['process_cost_eur'],min),(lambda r:r['schedule']['duration_min'],min),(lambda r:tuple(sorted(r['selected'].items())),min)]:
                target=fn(map(f,good)); good=[r for r in good if f(r)==target]
            self.assertEqual(good,[w])
    def test_tight(self):
        x=select(STOCKS['tight'],STATIONS,SKILLS,150,200); self.assertEqual(x['winner']['needs']['raw_g'],2779); self.assertEqual(x['status'],'all')
    def test_reserve_plan(self):
        l=Ledger(Path(self.tmp.name)/'actual.db'); l.seed(STOCKS['tight']); x=select(STOCKS['tight'],STATIONS,SKILLS,150,200); self.assertEqual(reserve_plan(l,'batch',x),'reserved'); self.assertEqual(l.inventory()['raw_g']['available'],21); self.assertEqual(reserve_plan(l,'batch2',x),'insufficient'); l.finish('batch','released'); self.assertEqual(l.inventory()['raw_g']['available'],2800)
    def test_no_plan(self):
        x=select(STOCKS['ample'],PROFILES['no_test'],SKILLS,150,200); self.assertEqual(reserve_plan(self.l,'empty',x),'no_plan')
