import unittest
from itertools import combinations
from scalabilitas_fabrilis.engine import series,run as series_run
from capacitas_productiva.engine import BASE,workload,schedule,evaluate,choose
from industrialisatio_systemica.engine import compare,run,INTERNAL,OPTIONS

class IndustrialisationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.bench=run()
    def test_series_count(self): self.assertEqual(len(series_run()),14)
    def test_zero(self): self.assertEqual(series('standard',0)['cost_cents'],0)
    def test_series_cost(self):
        for n in (1,4,16,32):
            self.assertEqual(series('standard',n)['cost_cents'],32250*n+3000)
            self.assertEqual(series('efficient',n)['cost_cents'],36334*n+5000)
    def test_mass(self):
        for r in series_run(): self.assertEqual(r['raw_g'],r['net_g']+r['residue_g'])
    def test_negative(self):
        for n in (-1,True,1.2):
            with self.assertRaises(ValueError): series('standard',n)
    def test_missing_station(self): self.assertEqual(schedule(workload(0,1),BASE)['status'],'missing_station')
    def test_cycle(self):
        with self.assertRaises(ValueError): schedule([dict(id='x',station='transport',minutes=1,deps=['x'])],BASE)
    def test_capacity(self):
        self.assertEqual(choose(8,BASE,180,16000,500)['best']['units'],3)
        self.assertEqual(choose(8,{**BASE,'forming_station':2},180,16000,500)['best']['units'],5)
    def test_resources(self):
        self.assertIn('raw',evaluate(1,0,BASE,180,1874,100)['reasons']); self.assertIn('energy',evaluate(1,0,BASE,180,1875,99)['reasons'])
    def test_internal(self):
        x=compare(8,180,16000,500,80000,True,True); r=next(r for r in x['candidates'] if r['option']=='internal_forming'); self.assertEqual(r['period_units'],[1,5]); self.assertEqual(r['expansion_material_g'],500); self.assertEqual(r['capacity_after']['forming_station'],2)
        self.assertTrue(set(o['id'] for o in INTERNAL)<=set(o['id'] for o in r['periods'][0]['schedule']['timeline']))
    def test_core(self):
        x=compare(4,180,8000,500,80000,False,True); self.assertIn('missing_external_core',next(r for r in x['candidates'] if r['option']=='internal_forming')['reasons'])
    def test_qualification(self):
        for x in self.bench:
            if not x['qualification']: self.assertEqual([r['option'] for r in x['candidates'] if r['admissible']],['none'])
    def test_benchmark(self): self.assertEqual(len(self.bench),64); self.assertEqual(sum(r['evaluated'] for x in self.bench for r in x['candidates']),8640)
    def test_timeline_and_accounting(self):
        for x in self.bench:
            for r in x['candidates']:
                if not r['admissible']: continue
                self.assertEqual(r['units'],sum(r['period_units'])); self.assertLessEqual(r['capital_cents'],x['capital_cents'])
                internal=r['option']=='internal_forming'
                self.assertEqual(r['raw_g'],sum(p['raw_g'] for p in r['periods'])+500*internal)
                self.assertEqual(r['energy_wh'],sum(p['energy_wh'] for p in r['periods'])+50*internal)
                self.assertEqual(r['total_cost_cents'],r['capital_cents']+sum(p['cost_cents'] for p in r['periods']))
                for i,p in enumerate(r['periods']):
                    self.assertLessEqual(p['units'],x['demand']); self.assertLessEqual(p['raw_g']+500*(internal and i==0),x['raw_limit']); self.assertLessEqual(p['energy_wh']+50*(internal and i==0),x['energy_limit']); self.assertEqual(p['raw_g'],p['net_g']+p['residue_g'])
                    rows=p['schedule']['timeline']; byid={o['id']:o for o in rows}; caps=BASE if i==0 else r['capacity_after']
                    self.assertLessEqual(max((o['end'] for o in rows),default=0),x['horizon']); self.assertLessEqual(p['workload_lower_bound_min'],p['schedule']['duration_min'])
                    for o in rows:
                        self.assertEqual(o['end']-o['start'],o['minutes']); self.assertLess(o['machine'],caps[o['station']]); self.assertTrue(all(byid[d]['end']<=o['start'] for d in o['deps']))
                    for a,b in combinations(rows,2):
                        if (a['station'],a['machine'])==(b['station'],b['machine']): self.assertTrue(a['end']<=b['start'] or b['end']<=a['start'])
    def test_selection(self):
        for x in self.bench:
            good=[r for r in x['candidates'] if r['admissible']]
            for field,fn in [('units',max),('total_cost_cents',min),('energy_wh',min),('raw_g',min),('option',min)]:
                best=fn(r[field] for r in good); good=[r for r in good if r[field]==best]
            self.assertEqual(good,[x['winner']])
