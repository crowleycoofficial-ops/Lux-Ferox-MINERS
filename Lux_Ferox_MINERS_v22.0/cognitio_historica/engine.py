"""Exact toy distributions; not a model of real synapses or historical transmission rates."""
from fractions import Fraction as F
from nidus_ferox.engine import require
NAMES=('ring','cross','stripes')
P={'uniform':(F(1,3),)*3,'shared_bias':(F(3,5),F(3,10),F(1,10))}
def joint(p,copy):
    require(len(p)==3 and all(isinstance(v,F) and v>=0 for v in p) and sum(p)==1 and isinstance(copy,F) and 0<=copy<=1,'invalid distribution')
    return [[p[i]*((1-copy)*p[j]+copy*int(i==j)) for j in range(3)] for i in range(3)]
def row(name,p,c):
    j=joint(p,c);same=sum(j[i][i] for i in range(3));return {'model':name,'p':[str(x) for x in p],'copy':str(c),'joint':[[str(x) for x in r] for r in j],'p_same':str(same),'p_same_float':float(same)}
def run():
    # Two distinct mechanisms yield exactly the same probability of a matching pair.
    # Independent biased collision = 23/50; uniform mixture c=(23/50-1/3)/(2/3)=19/100.
    a=row('independent_uniform',P['uniform'],F(0));b=row('independent_shared_bias',P['shared_bias'],F(0));c=row('uniform_copy_mixture',P['uniform'],F(19,100))
    return {'schema':'cognitio_historica.report.v1','synthetic':True,'models':[a,b,c],'match_event_nonidentifiable':b['p_same']==c['p_same'],'full_joint_equal':b['joint']==c['joint'],'biological_claim':'NOT_ESTABLISHED','residues':[{'kind':'MATCH_EVENT_NONIDENTIFIABLE','scope':'shared preferences and copying can have equal aggregate match rates'},{'kind':'NO_NEURAL_DATA','scope':'shared bias is an illustrative mathematical assumption, not measured neural mechanism'}]}
