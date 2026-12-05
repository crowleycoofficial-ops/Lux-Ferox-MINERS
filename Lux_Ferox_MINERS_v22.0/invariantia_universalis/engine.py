"""Distinguish conserved extensive quantity from dissipated quadratic functional."""
from fractions import Fraction as F
from canonica import engine as c
from translatio_scientifica import engine as t
from invariantia_physica import engine as inv

def quantities(s,x):
    return s['capacity']*sum(x),s['capacity']*sum(v*v for v in x)/2

def run():
    rows=[]
    for n,p in c.CASES:
        for d in c.DOMAINS:
            s=c.specimen(n,p,d);hist=t.physical_history(s);q=[quantities(s,x) for x in hist]
            conserved=all(a==q[0][0] for a,b in q)
            monotone=all(a[1]>=b[1] for a,b in zip(q,q[1:]))
            invariants=all(all(inv.checks(hist[0],x,s['edges']).values()) for x in hist)
            assert conserved and monotone and invariants
            rows.append({'geometry':n,'profile':p,'domain':d,'conserved_quantity':str(q[0][0]),'conserved_unit':s['conserved_unit'],'quadratic_initial':str(q[0][1]),'quadratic_final':str(q[-1][1]),'quadratic_unit':s['quadratic_unit'],'quadratic_strictly_decreases':q[-1][1]<q[0][1],'conserved':conserved,'quadratic_nonincreasing':monotone,'five_invariants':invariants})
    return {'schema':'invariantia.universalis.fixed.v1','cases':rows,'conservation_pass':sum(r['conserved'] for r in rows),'nonincrease_pass':sum(r['quadratic_nonincreasing'] for r in rows),'strict_decrease_by_domain':{d:sum(r['domain']==d and r['quadratic_strictly_decreases'] for r in rows) for d in c.DOMAINS},'proof':'A=I-L/8 is symmetric doubly stochastic in canonical coordinates. It preserves sums and contracts the Euclidean norm by Jensen; positive scalar scaling and permutation preserve these statements. Physical conserved quantities are heat excess, charge, momentum. Quadratic function is not thermal energy; it is electrical stored energy or mechanical kinetic energy in the other two cases.','residues':[{'kind':'CANONICAL_MAP_DECLARED_NOT_DISCOVERED'},{'kind':'QUADRATIC_NOT_UNIVERSAL_PHYSICAL_ENERGY'},{'kind':'PHYSICAL_VALIDATION_ABSENT'}],'physical_validation':False}
