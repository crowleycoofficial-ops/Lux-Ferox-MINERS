"""Independent arithmetic checks of fixed checkpoint claims, not cryptographic proofs."""
from fractions import Fraction as F
from memoria_persistens.engine import METHODS,H,CHECKPOINTS,slot
from nidus_ferox.engine import require,sha
from isomorphia_formalis.engine import verify_certificate
from memoria_computationalis.engine import VERSION,SIGNATURE

def independent(method,n):
    slot(method,n)
    # Closed-form discrete factor from the Taylor polynomial, independent of stored recurrence.
    if method=='euler': return (1-H)**n
    return sum(((-H)**k/F(d) for k,d in enumerate((1,1,2,6,24))),F(0))**n

def verify_checkpoint(a,parent=None):
    require(type(a) is dict and a.get('schema')=='actum.decay.v1','invalid checkpoint')
    method,n=a['method'],a['n'];slot(method,n);i=CHECKPOINTS.index(n)
    require(a.get('h')==str(H) and a.get('kernel')==VERSION and a.get('signature')==SIGNATURE and a.get('initial')=='1','context mismatch')
    require(a.get('status')==('COMPLETE' if n==32 else 'PARTIAL') and a.get('physical_validation') is False,'status mismatch')
    require(a.get('assumptions')==['fixed autonomous scalar y_prime=-y','exact rational discrete recurrence'],'assumptions mismatch')
    require(set(a)=={'schema','method','kernel','signature','h','initial','n','value','dependencies','status','updates','assumptions','physical_validation'},'unexpected fields')
    if i==0: require(parent is None and a['dependencies']==[] and a['updates']==0,'genesis mismatch')
    else:
        require(type(parent) is dict and parent.get('method')==method and parent.get('n')==CHECKPOINTS[i-1] and a['dependencies']==[sha(parent)] and a['updates']==n-CHECKPOINTS[i-1],'dependency mismatch')
        require(parent.get('value')==str(independent(method,CHECKPOINTS[i-1])),'parent value mismatch')
    require(a['value']==str(independent(method,n)),'independent arithmetic mismatch')
    return {'asset':sha(a),'method':'exact_discrete_power','status':'PASS','physical_validation':False}

def physical_checks(a,certs):
    from calculus_communis.engine import physical_reference
    rows=[]
    for c in certs:
        verify_certificate(c);v=F(a['value'])*c['state_scale']; t=H*a['n']*c['time_scale_s']
        require(v==physical_reference(a['method'],H,a['n'],c['state_scale'],c['time_scale_s']),'physical-coordinate arithmetic mismatch')
        rows.append({'asset':sha(a),'certificate':sha(c),'domain':c['domain'],'unit':c['unit'],'time_s':str(t),'value':str(v),'status':'PASS_DISCRETE_COORDINATES'})
    return rows
