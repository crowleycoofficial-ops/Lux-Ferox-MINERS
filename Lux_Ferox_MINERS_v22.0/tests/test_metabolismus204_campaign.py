import unittest
from itertools import product
from functools import lru_cache
from circulatio_materiae.engine import balance
from symbiosis_energetica.engine import heat_balance
from metabolismus_industrialis.engine import choose,run,step,totals,score

# Independent dynamic-programming oracle, with explicit inherited lot-199 constants.
def oracle(raw,elec,q,temp):
    @lru_cache(None)
    def dp(t,p):
        if t==0:return (0,0,0,0)
        candidates=[dp(t-1,p)]
        for n,(gross,variable,setup,work,setupwh),rec,heat in product(range(1,4),((1875,32250,3000,90,10),(1667,36334,5000,60,15)),(False,True),(False,True)):
            if rec and not q:continue
            feed=min(p,1000) if rec else 0
            if rec and not feed:continue
            recovered=feed*4//5
            source=n*work*3//5
            delivery=min(n*60,source*4//5) if heat and temp>=65 else 0
            if heat and not delivery:continue
            v=n*gross-recovered; e=n*work+setupwh+(feed+19)//20+(delivery+9)//10
            h=n*60-delivery
            if v>raw or e>elec:continue
            c=n*variable+setup-2*recovered+feed//2+(e+4)//5+(h+9)//10
            later=dp(t-1,p-feed+n*(gross-1500))
            candidates.append(tuple(a+b for a,b in zip((-n,v,e+h,c),later)))
        return min(candidates)
    return dp(3,0)

class MetabolismTests(unittest.TestCase):
    def test_mass(self):
        for p,g,n in product((0,1,375,1500),(0,1,1667,1875),(0,1,1500)):
            if n>g:continue
            for r in (False,True):
                b=balance(p,g,n,r,True)
                self.assertEqual(p+b['virgin_g'],n+b['pending_end_g']+b['recovery_reject_g'])
                self.assertEqual(g,b['virgin_g']+b['recovered_g'])
    def test_recovery_yield(self):
        self.assertEqual(balance(375,1875,1500,True,True)['recovered_g'],300)
    def test_recovery_capacity(self):
        self.assertEqual(balance(2000,1875,1500,True,True)['feed_g'],1000)
    def test_no_current_residue(self):
        self.assertEqual(balance(0,1875,1500,True,True)['recovered_g'],0)
    def test_unqualified(self):
        with self.assertRaises(ValueError):balance(375,1875,1500,True,False)
    def test_invalid_material(self):
        for args in [(-1,1,1,False,True),(0,1,2,False,True),(True,1,1,False,True)]:
            with self.assertRaises(ValueError):balance(*args)
    def test_thermal_grade(self):
        self.assertEqual(heat_balance(90,60,64,55,True)['delivered_wh'],0)
        self.assertEqual(heat_balance(90,60,65,55,True)['delivered_wh'],43)
    def test_thermal_balance(self):
        for p,d,t,r in product(range(0,100,3),range(0,100,7),(40,65,80),(False,True)):
            h=heat_balance(p,d,t,55,r)
            self.assertEqual(h['source_heat_wh'],h['unrecovered_source_wh']+h['transfer_loss_wh']+h['delivered_wh'])
            self.assertEqual(d,h['delivered_wh']+h['external_heat_wh'])
            self.assertLessEqual(h['source_heat_wh'],p)
            self.assertGreaterEqual(h['unrecovered_source_wh'],0)
    def test_thermal_invalid(self):
        with self.assertRaises(ValueError):heat_balance(-1,10,80,55,True)
    def test_auxiliary(self):
        self.assertEqual(heat_balance(90,60,80,55,True)['aux_electricity_wh'],5)
    def test_no_resources(self):
        self.assertEqual(choose(0,0,True,80)['winner']['totals']['units'],0)
    def test_constraints(self):
        for x in run():
            rows=x['winner']['periods']; t=x['winner']['totals']; p=0
            for r in rows:
                self.assertEqual(r['material']['pending_start_g'],p)
                p=r['material']['pending_end_g']
                self.assertLessEqual(r['material']['virgin_g'],x['raw_cap_g'])
                self.assertLessEqual(r['electricity_wh'],x['electricity_cap_wh'])
                if not x['qualified_recovery']:self.assertEqual(r['material']['recovered_g'],0)
            self.assertEqual(t['virgin_g'],t['net_g']+t['pending_end_g']+t['reject_g'])
    def test_independent_selection(self):
        for x in run():
            self.assertEqual(score(x['winner']['totals']),oracle(x['raw_cap_g'],x['electricity_cap_wh'],x['qualified_recovery'],x['source_c']))
    def test_variants(self):
        a=choose(6500,450,True,80,False,False)['winner']['totals']
        b=choose(6500,450,True,80)['winner']['totals']
        self.assertEqual(a['units'],b['units']);self.assertLess(b['virgin_g'],a['virgin_g']);self.assertLess(b['external_heat_wh'],a['external_heat_wh']);self.assertGreater(b['electricity_wh'],a['electricity_wh'])
    def test_determinism(self):
        self.assertEqual(choose(4500,250,True,80),choose(4500,250,True,80))
