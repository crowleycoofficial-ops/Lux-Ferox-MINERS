"""Fixed offline passive two-cell discrete model; exact arithmetic for comparisons."""
from fractions import Fraction as F
from synthesis.engine import C, CASES, PROFILES, STEPS
from model_pluralis.engine import run as source_run
from nidus_ferox.engine import require,sha
LEVELS=('local','modal','mean')

def restrict(pair):
    return sum(c*y for c,y in zip(C,pair))/sum(C)

def lift(mean,gap=F(0)):
    return mean+C[1]/sum(C)*gap,mean-C[0]/sum(C)*gap

def history(case,profile,level):
    require(case in CASES and profile in PROFILES and level in LEVELS,'unknown fixed configuration')
    g,a=CASES[case];u=1-a;v=u-g*sum(1/c for c in C)
    x,y=PROFILES[profile];m=restrict((x,y));d=x-y;out=[]
    for t in range(STEPS+1):
        if level=='local':
            out.append((x,y));q=g*(x-y);x,y=u*x-q/C[0],u*y+q/C[1]
        elif level=='modal':
            out.append(lift(m,d));m,d=u*m,v*d
        else:
            out.append(lift(m));m=u*m
    return out

def error(a,b):return max(abs(x-y) for x,y in zip(a,b))

def run():
    source=source_run();rows=[]
    for exp in source['experiments']:
        c,p=exp['case'],exp['profile'];ref=history(c,p,'local');modal=history(c,p,'modal');mean=history(c,p,'mean')
        require(ref==modal,'modal mismatch')
        require(ref==[tuple(map(F,r['excess_K']['coupled_reference'])) for r in exp['history']],'source mismatch')
        require(all(restrict(x)==restrict(y) for x,y in zip(ref,mean)),'mean mismatch')
        errors=[error(x,y) for x,y in zip(ref,mean)]
        rows.append({'case':c,'profile':p,'modal_max_error_K':'0','mean_max_error_K':str(max(errors)), 'mean_final_error_K':str(errors[-1]),'mean_error_K':list(map(str,errors)),'exact_mean':True})
    return {'schema':'fidelitas.report.v1','source_sha256':sha(source),'comparisons':rows,'levels':{'local':2,'modal':2,'mean':1},'exact_state_checks':len(rows)*(STEPS+1),'residues':[{'kind':'FIDELITY_SCOPE','note':'Modal form is a change of basis, not a reduction in state dimension. Mean retains global energy, not local temperature.'}]}
