"""Three fixed likelihood families; test classification and false alarms exactly."""
from fractions import Fraction as F
from ego_scientificum.engine import PATHS,REGIMES
from memoria_adaptiva.engine import scenario_weights

def run():
    stable=[z for k,z in REGIMES.items() if k.startswith('stable')];change=[z for k,z in REGIMES.items() if not k.startswith('stable')]
    def marginal(zs):return [sum(a)/len(zs) for a in zip(*(scenario_weights(z,F(3,4)) for z in zs))]
    laws={'STABLE':marginal(stable),'CHANGE':marginal(change),'FAIR_NOISE':[F(1,256)]*256}
    assert all(sum(a)==1 for a in laws.values())
    rows={k:{'STABLE':F(0),'CHANGE':F(0),'FAIR_NOISE':F(0),'TIE':F(0)} for k in laws};ties=0;witness=None
    for i,bits in enumerate(PATHS):
        scores={k:v[i] for k,v in laws.items()};top=max(scores.values());best=[k for k,v in scores.items() if v==top];pred=best[0] if len(best)==1 else 'TIE';ties+=len(best)>1
        for k,v in scores.items():rows[k][pred]+=v
        if witness is None and pred=='CHANGE':witness={'bits':list(bits),'likelihoods':{k:str(v) for k,v in scores.items()}}
    tests={str(t):{k:str(sum(v for i,v in enumerate(law) if laws['CHANGE'][i]>=t*max(laws['STABLE'][i],laws['FAIR_NOISE'][i]))) for k,law in laws.items()} for t in (F(1),F(2),F(4))}
    return {'schema':'deviatio143.v1','confusion':{k:{j:str(v) for j,v in row.items()} for k,row in rows.items()},'likelihood_ratio_thresholds':tests,'ties':ties,'overlap_paths':sum(all(v[i]>0 for v in laws.values()) for i in range(256)),'witness':witness,'priors':'uniform across families, uniform regimes within family','offline_fixed_families':True}
