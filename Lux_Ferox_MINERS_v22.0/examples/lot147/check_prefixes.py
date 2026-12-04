"""Independent aggregation by prefix instead of complete eight-bit paths."""
from fractions import Fraction as F
from itertools import product
import json
from memoria_adaptiva.engine import RULES,trace
from metaheuristica.engine import HOLDOUT,heldout
from ego_scientificum.engine import accuracy

def verify():
    expected=heldout();checks=[]
    for name,(z,r) in HOLDOUT.items():
        for rule in RULES:
            pb=sb=acc=F(0)
            for i,state in enumerate(z):
                theta=r if state else 1-r
                for prefix in product((0,1),repeat=i):
                    w=F(1)
                    for a,b in zip(prefix,z):w*=r if a==b else 1-r
                    pre=trace(prefix+(0,),rule)[-1][0]
                    assert pre==trace(prefix+(1,),rule)[-1][0]
                    forecast=F(1,4)+pre/2
                    pb+=w*((1-theta)*forecast**2+theta*(1-forecast)**2)
                    for b,prob in ((0,1-theta),(1,theta)):
                        post=trace(prefix+(b,),rule)[-1][1]
                        sb+=w*prob*(post-state)**2;acc+=w*prob*accuracy(post,state)
            for key,score in (('predictive_brier',pb/8),('state_brier',sb/8),('accuracy',acc/8)):
                match=score==F(expected[name][rule][key]);checks.append({'scenario':name,'rule':rule,'metric':key,'match':match})
    assert all(c['match'] for c in checks)
    return {'method':'prefix enumeration, independent aggregation using inherited trace implementation','checks':checks,'passed':len(checks)}
if __name__=='__main__':print(json.dumps(verify(),indent=2))
