"""Lot 176: exact asymptotic classification, independent of finite trace."""
from fractions import Fraction as F
from couplatio.engine import run as coupling,TARGET

def assess(row):
    p=F(row['pole']); xs=list(map(F,row['trajectory']))
    status='asymptotic' if abs(p)<1 else 'marginal' if abs(p)==1 else 'unstable'
    expected=[TARGET+(xs[0]-TARGET)*p**i for i in range(len(xs))]
    if xs!=expected: raise ValueError('trajectory mismatch')
    return {**row,'status':status,'oscillatory':p<0,'final_error':str(abs(xs[-1]-TARGET)),'physical_range_violation':any(x<0 or x>160 for x in xs)}
def run(): return {'schema':'stabilitas176.v1','rows':[assess(r) for r in coupling()['rows']],'physical_validation':False}
