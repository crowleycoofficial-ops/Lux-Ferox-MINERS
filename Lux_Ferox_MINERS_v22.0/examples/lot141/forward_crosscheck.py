"""Independent forward joint-mass cross-check, run from repository root.
python -m examples.lot141.forward_crosscheck
"""
from fractions import Fraction as F
import json
from ego_scientificum.engine import PATHS,trajectory

def run():
    checks=0
    for rule,h in [('STATIC',F(0)),('HAZARD_1_8',F(1,8)),('MEMORYLESS',F(1,2))]:
        for bits in PATHS:
            low=high=F(1,2)
            for i,b in enumerate(bits):
                if i:low,high=(1-h)*low+h*high,h*low+(1-h)*high
                pre=high/(low+high)
                low*=F(1,4) if b else F(3,4)
                high*=F(3,4) if b else F(1,4)
                if (pre,high/(low+high))!=trajectory(bits,rule)[i]:raise AssertionError((rule,bits,i))
                checks+=1
    return {'method':'independent unnormalized two-state forward masses','exact_step_checks':checks,'status':'PASS'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
