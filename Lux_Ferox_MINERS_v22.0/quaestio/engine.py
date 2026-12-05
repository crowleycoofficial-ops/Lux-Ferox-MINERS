from itertools import product
from nidus_ferox.engine import require,sha
from palaeologia.engine import candidates

def run(paleo):
    require(paleo['synthetic'] is True,'synthetic corpus only')
    a,b=paleo['observations'];require([a['id'],b['id']]==['A','B'],'fragment order')
    pairs=[{'A':x,'B':y,'class':'SAME_PATTERN' if x==y else 'DIFFERENT_PATTERN'} for x,y in product(candidates(a['pixels']),candidates(b['pixels']))]
    require(bool(pairs),'no compatible hypothesis')
    return {'schema':'quaestio.report.v1','source_sha256':sha(paleo),'hypotheses':pairs,'prior':'uniform over compatible ordered pairs, illustrative','question':'Do both fragments have the same template within this finite catalogue?','origin_question':'NOT_IDENTIFIABLE_FROM_PATTERN_EQUALITY','synthetic':True}
