"""Finite synthetic catalog, exact partitions, floating-point entropy in bits."""
from collections import Counter
from itertools import combinations
from math import log2, fsum
from observabilitas.engine import STATES,NAMES,observe
from nidus_ferox.engine import require

def subsets():
    return tuple(s for k in range(len(NAMES)+1) for s in combinations(NAMES,k))

def partition(names):
    require(len(names)<=len(NAMES) and len(set(names))==len(names) and set(names)<=set(NAMES),'invalid observers')
    return Counter(tuple(observe(s,n) for n in names) for s in STATES)

def entropy(counts):
    n=sum(counts)
    return -fsum((v/n)*log2(v/n) for v in counts if v) if n else 0.

def metrics(names):
    p=partition(names); counts=list(p.values()); h=entropy(counts)
    return {'observers':list(names),'signatures':len(p),'information_bits':h,'remaining_bits':fsum(v/len(STATES)*log2(v) for v in counts),'uniquely_identified_states':sum(v==1 for v in counts),'worst_class_size':max(counts)}

def run():
    contexts=[(),('total',),('a0',),('total','a0'),('total','a0','a1'),NAMES]
    rows=[]
    for names in contexts:
        m=metrics(names);m['marginals']=[{'observer':n,'gain_bits':metrics(names+(n,))['information_bits']-m['information_bits']} for n in NAMES if n not in names];rows.append(m)
    return {'schema':'pertinentia.report.v1','prior':'uniform over 162 synthetic states','initial_entropy_bits':log2(len(STATES)),'contexts':rows,'residues':[{'kind':'GLOBAL_INFORMATION_NOT_POINTWISE_SUFFICIENCY'},{'kind':'DETERMINISTIC_DUPLICATE_ZERO_GAIN'}]}
