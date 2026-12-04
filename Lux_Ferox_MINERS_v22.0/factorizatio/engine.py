"""Structural sharing for the fixed corpus only."""
from graphus_computationalis.engine import build,metrics
from nidus_ferox.engine import require

def run():
    a,b=(metrics(build(m)) for m in ('direct','shared'))
    require(a['outputs']==b['outputs'] and a['depth']==b['depth'],'graph output/depth mismatch')
    return {'schema':'factorizatio.report.v1','direct':a,'shared':b,'multiplications_avoided':a['multiplications']-b['multiplications'],'reduction_fraction':(a['multiplications']-b['multiplications'])/a['multiplications'],'scope':'Fixed structural prefix sharing; not general symbolic equivalence or arbitrary compilation.'}
