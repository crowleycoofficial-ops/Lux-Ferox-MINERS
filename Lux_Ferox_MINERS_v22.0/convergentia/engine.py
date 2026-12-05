"""Finite mathematical study of rectangular decorative panels, unitless."""
from nidus_ferox.engine import require
from math import isqrt
AREAS=(24,36,48,60,64,72)

def pairs(area):
    require(type(area) is int and area in AREAS,'unsupported area')
    return [(w,area//w) for w in range(1,isqrt(area)+1) if area%w==0]

def solve(area):
    candidates=pairs(area)
    # Independent formulations: enumerate all ordered rectangles vs nearest divisor.
    exhaustive=min((2*(w+h),min(w,h),max(w,h)) for w in range(1,area+1) for h in range(1,area+1) if w*h==area)
    w,h=candidates[-1]; direct=(2*(w+h),w,h)
    require(exhaustive==direct,'independent formulation disagreement')
    return {'area':area,'shape':[w,h],'perimeter':direct[0],'ordered_checks':area**2,'divisor_checks':isqrt(area),'candidates':[list(p) for p in candidates],'agree':True}

def run():
    return {'schema':'convergentia.report.v1','synthetic':True,'rows':[solve(a) for a in AREAS],'historical_inference':'NOT_ESTABLISHED','residues':[{'kind':'CONVERGENCE_NOT_TRANSMISSION','scope':'two mathematical formulations reach the same optimum; no historical or cognitive evidence'}]}
