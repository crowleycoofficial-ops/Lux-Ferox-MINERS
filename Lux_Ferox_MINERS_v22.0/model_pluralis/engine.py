"""Three fixed passive thermal descriptions on the SYNTHESIS discrete clock."""
from fractions import Fraction as F
from synthesis.engine import C, CASES, PROFILES, STEPS, modes, simulate
from nidus_ferox.engine import require, sha
MODELS=('coupled_reference','lumped','uncoupled')

def energy(pair):
    return sum(c*y for c,y in zip(C,pair))

def predict(model,case,profile,t):
    require(isinstance(model,str) and model in MODELS,'unknown model')
    require(isinstance(case,str) and case in CASES,'unknown case')
    require(isinstance(profile,str) and profile in PROFILES,'unknown profile')
    require(type(t) is int and 0<=t<=STEPS,'invalid time')
    g,a=CASES[case]; initial=PROFILES[profile]
    if model=='coupled_reference':return modes(initial,g,a,t)
    if model=='uncoupled':return tuple(y*(1-a)**t for y in initial)
    m=energy(initial)/sum(C)*(1-a)**t
    return (m,m)

def run():
    experiments=[]
    for case in CASES:
        for profile in PROFILES:
            source=simulate(case,profile)
            history=[]
            for t,row in enumerate(source['history']):
                values={m:predict(m,case,profile,t) for m in MODELS}
                require(values[MODELS[0]]==tuple(map(F,row['excess_K'])),'reference mismatch')
                require(all(energy(v)==F(row['energy_J']) for v in values.values()),'energy mismatch')
                history.append({'step':t,'excess_K':{m:[str(x) for x in v] for m,v in values.items()},'energy_J':row['energy_J']})
            experiments.append({'case':case,'profile':profile,'source_sha256':sha(source),'history':history})
    return {'schema':'model_pluralis.report.v1','models':list(MODELS),'experiments':experiments,'steps':STEPS,'physical_validation':False,'residues':[{'kind':'MODEL_SCOPE','note':'Shared fixed discrete equations and parameters; not independent physical models or empirical evidence.'}]}
