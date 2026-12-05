"""Fixed two-cell passive, discrete, synthetic thermal model; no external inputs."""
from fractions import Fraction as F
from itertools import product
from nidus_ferox.engine import require
G=(F(1,8),F(1,4))
STATES=tuple(product(range(9),range(9),G))
TRUTH=(6,4,G[1])
UNIFORM=(5,5,G[1])
NAMES=('total','total_copy','a0','a0_copy','a1','b0','gap','b1')
GROUPS={'total':'calorimetry','total_copy':'calorimetry','a0':'thermometer_a','a0_copy':'thermometer_a','a1':'thermometer_a','b0':'thermometer_b','gap':'contrast','b1':'thermometer_b'}

def row(name,g):
    require(name in NAMES and g in G,'unknown fixed observer or coupling')
    return {'total':(1,1),'total_copy':(1,1),'a0':(1,0),'a0_copy':(1,0),'a1':(1-g,g),'b0':(0,1),'gap':(1,-1),'b1':(g,1-g)}[name]

def observe(s,name):
    a,b,g=s;u,v=row(name,g);return F(u*a+v*b)

def rank(rows):
    rows=tuple(rows)
    if any(a*d-b*c for a,b in rows for c,d in rows):return 2
    return int(any(a or b for a,b in rows))

def encode(s):return [s[0],s[1],str(s[2])]

def run():
    suites=((),('total',),('total','total_copy'),('a0',),('a0','a1'),('total','gap'),('total','a0','a0_copy'))
    cases=[{'g':str(g),'observers':list(names),'rank':rank(row(n,g) for n in names)} for g in G for names in suites]
    for a,b,g in STATES:
        x,y=observe((a,b,g),'a1'),observe((a,b,g),'b1')
        require(x+y==a+b and min(a,b)<=x<=max(a,b) and min(a,b)<=y<=max(a,b),'passive balance')
        require(x==a-g*(a-b) and y==b+g*(a-b),'independent flux check')
    return {'schema':'observabilitas.report.v1','states':len(STATES),'state_coordinates':['initial excess A K','initial excess B K','dimensionless step coupling'],'known_coupling_ranks':cases,'exact_balance_checks':len(STATES),'scope':'two unit-capacity cells; one discrete step; no ambient exchange; exact finite synthetic catalog','residues':[{'kind':'RANK_CONDITIONAL_ON_KNOWN_COUPLING'}]}
