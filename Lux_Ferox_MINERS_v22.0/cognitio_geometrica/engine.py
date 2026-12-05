"""Exact cyclic motif descriptors, not a neural or archaeological model."""
from nidus_ferox.engine import require,sha
from rupestris_vision.engine import template,NAMES
import numpy as np
from itertools import combinations
N=12
A=(0,1,4,6); B=(0,1,3,7)

def validate(points):
    require(type(points) is tuple and len(points)==4 and all(type(x) is int and 0<=x<N for x in points) and len(set(points))==4,'four distinct positions required')
    return tuple(sorted(points))

def canonical(points):
    p=validate(points)
    return min(tuple(sorted((s*x+k)%N for x in p)) for s in (-1,1) for k in range(N))

def autocorrelation(points):
    p=set(validate(points))
    return [sum((x+k)%N in p for x in p) for k in range(N)]

def image_signature(mask):
    require(isinstance(mask,np.ndarray) and mask.shape==(48,48) and mask.dtype==bool,'48x48 bool mask required')
    variants=[np.rot90(a,k).tobytes().hex() for a in (mask,np.fliplr(mask)) for k in range(4)]
    return sha(min(variants))

def run():
    rows=[]
    for name in NAMES:
        m=template(name); sig=image_signature(m)
        variants=[image_signature(np.rot90(a,k)) for a in (m,np.fliplr(m)) for k in range(4)]
        rows.append({'name':name,'signature':sig,'dihedral_matches':sum(v==sig for v in variants),'pixels':int(m.sum())})
    classes={canonical(p) for p in combinations(range(N),4)}
    groups={}
    for p in sorted(classes):groups.setdefault(tuple(autocorrelation(p)),[]).append(list(p))
    ambiguous=[v for v in groups.values() if len(v)>1]
    a,b=autocorrelation(A),autocorrelation(B)
    same=a==b; congruent=canonical(A)==canonical(B)
    return {'schema':'cognitio_geometrica.report.v1','synthetic':True,'images':rows,'distinct_image_signatures':len({r['signature'] for r in rows}),'cyclic_counterexample':{'a':list(A),'b':list(B),'autocorrelation_a':a,'autocorrelation_b':b,'same_autocorrelation':same,'dihedral_equivalent':congruent,'canonical_a':list(canonical(A)),'canonical_b':list(canonical(B))},'exhaustive':{'subsets':495,'dihedral_classes':len(classes),'autocorrelation_classes':len(groups),'ambiguous_groups':ambiguous},'neural_validation':False,'residues':[{'kind':'HOMOMETRIC_MOTIFS','scope':'equal cyclic autocorrelation does not establish congruence'},{'kind':'NO_COGNITIVE_VALIDATION','scope':'geometric descriptors are not neural observations'}]}
