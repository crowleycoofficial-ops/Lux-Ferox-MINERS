"""Exact weighted reliability bins on a specified ensemble of synthetic regimes."""
from fractions import Fraction as F
from ego_scientificum.engine import PATHS,REGIMES
from memoria_adaptiva.engine import RULES,trace,scenario_weights

def calibration(regimes,rule):
    bins=[[F(0)]*3 for _ in range(10)];brier=F(0);exact={}
    for z in regimes:
        for bits,w in zip(PATHS,scenario_weights(z,F(3,4))):
            w/=len(regimes)*8
            for (_,p),y in zip(trace(bits,rule),z):
                j=min(9,int(p*10));bins[j][0]+=w;bins[j][1]+=w*p;bins[j][2]+=w*y;brier+=w*(p-y)**2
                a,b=exact.get(p,(F(0),F(0)));exact[p]=(a+w,b+w*y)
    ece=sum(abs(a-b) for w,a,b in bins);exact_gap=sum(abs(p*w-y) for p,(w,y) in exact.items())
    return {'ece10':str(ece),'exact_probability_gap':str(exact_gap),'state_brier':str(brier),'bins':[{'mass':str(w),'mean_p':str(a/w),'frequency':str(b/w)} if w else {'mass':'0','mean_p':None,'frequency':None} for w,a,b in bins]}

def run():
    groups={'stable':tuple(z for k,z in REGIMES.items() if k.startswith('stable')),'changing':tuple(z for k,z in REGIMES.items() if not k.startswith('stable'))}
    return {'schema':'calibratio142.v1','groups':{g:{r:calibration(z,r) for r in RULES} for g,z in groups.items()},'weights':'equal regimes; exact observation probability; all 8 steps','bins':'[j/10,(j+1)/10), final bin includes 1'}
