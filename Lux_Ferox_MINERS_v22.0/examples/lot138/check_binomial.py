"""Independent two-phase binomial check of final acceptance probabilities.
Run from repository root: PYTHONPATH=. python examples/lot138/check_binomial.py
"""
from fractions import Fraction as F
from math import comb
import json
from validatio_transversalis.engine import REGIMES,RULES
from validatio_transversalis.campaign import run

def main():
    rows=[];report=run()['validatio_transversalis']['rows']
    for name,reg in REGIMES.items():
        p,q=(F(3,4) if reg[i] else F(1,4) for i in (0,4))
        for rule in RULES:
            result=mass=F(0)
            for a in range(5):
                for b in range(5):
                    w=comb(4,a)*p**a*(1-p)**(4-a)*comb(4,b)*q**b*(1-q)**(4-b);mass+=w
                    score={'BAYES':2*(a+b)-8,'PRIOR_FORT':2*(a+b)-10,'ASYMETRIE':3*(a+b)-16,'RESET':2*b-4}[rule]
                    result+=w*(score>0)
            assert mass==1 and result==F(report[name][rule]['final_accept_high'])
            rows.append({'regime':name,'rule':rule,'p_accept_high':str(result)})
    return {'method':'independent two-phase binomial counts, final score positive','checks':len(rows),'rows':rows}
if __name__=='__main__':print(json.dumps(main(),indent=2))
