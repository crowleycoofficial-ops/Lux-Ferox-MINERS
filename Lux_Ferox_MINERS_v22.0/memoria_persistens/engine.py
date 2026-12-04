"""ACTUM: immutable checkpoints for two fixed educational scalar recurrences."""
from fractions import Fraction as F
from memoria_computationalis.engine import factor, VERSION, SIGNATURE
from nidus_ferox.engine import require, sha

METHODS=('euler','rk4'); H=F(1,16); CHECKPOINTS=(0,8,16,32)
PREFIX='actum81bis:'

def slot(method,n):
    require(method in METHODS and type(n) is int and n in CHECKPOINTS,'unsupported checkpoint')
    return PREFIX+method+':'+str(n)

def checkpoint(method,n,parent=None):
    slot(method,n)
    i=CHECKPOINTS.index(n)
    if i==0:
        require(parent is None,'unexpected parent'); start=0; value=F(1); deps=[]
    else:
        start=CHECKPOINTS[i-1]
        require(type(parent) is dict and parent.get('schema')=='actum.decay.v1' and parent.get('method')==method and parent.get('n')==start and parent.get('h')==str(H) and parent.get('kernel')==VERSION and parent.get('signature')==SIGNATURE,'wrong checkpoint dependency')
        value=F(parent['value']); deps=[sha(parent)]
    for _ in range(n-start):value*=factor(method,H)
    return {'schema':'actum.decay.v1','method':method,'kernel':VERSION,'signature':SIGNATURE,'h':str(H),'initial':'1','n':n,'value':str(value),'dependencies':deps,'status':'COMPLETE' if n==32 else 'PARTIAL','updates':n-start,'assumptions':['fixed autonomous scalar y_prime=-y','exact rational discrete recurrence'],'physical_validation':False}

def rejection():
    from formalis.engine import analyze
    r=analyze('quadratic')
    return {'schema':'actum.rejection.v1','status':'REJECTED','specimen':'quadratic','reason':'DIFFERENT_NORMALIZED_RHS','formal_record':r,'dependencies':[],'physical_validation':False}
